"""Adapt the cloned AlignAR prompt, ladder converter and scorer to Hán–Việt."""
import argparse
import ast
from contextlib import redirect_stdout
from importlib.util import find_spec
import io
import json
import os
from pathlib import Path
import shlex
import ssl
import sys
from tempfile import NamedTemporaryFile
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

MODEL_DIR = Path(__file__).resolve().parent
DATA = MODEL_DIR.parent / "data/benchmark/tap-kho"
UPSTREAM = MODEL_DIR / "AlignAR"
HAN_KEY, VI_KEY = "Classical Chinese Sentence", "Vietnamese Sentence"
GEMINI_MODEL = "gemini-3.5-flash-lite"
KEY_NAMES = ("GEMINI_API_KEY", "GOOGLE_API_KEY")


def read_jsonl(name):
    return [json.loads(line) for line in (DATA / name).read_text(encoding="utf-8").splitlines()]


def write_jsonl(name, rows):
    content = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=DATA, delete=False) as temporary:
        temporary.write(content)
    Path(temporary.name).replace(DATA / name)


def prompt_template():
    # Read the upstream template without running its hard-coded API client or main loop.
    tree = ast.parse((UPSTREAM / "llmalign/llmaligner.py").read_text(encoding="utf-8"))
    template = next(ast.literal_eval(node.value) for node in tree.body
                    if isinstance(node, ast.Assign)
                    and any(getattr(target, "id", "") == "prompt_format" for target in node.targets))
    for source, target in (
        ("in Arabic", "in Classical Chinese"), ("in English", "in Vietnamese"),
        ("(Arabic)", "(Classical Chinese)"), ("(English)", "(Vietnamese)"),
        ("Arabic Sentence", HAN_KEY), ("English Sentence", VI_KEY),
        ("$line no$نظام القضاء", "§0§ …"), ("$line no$Law of the Judiciary", "§0§ …"),
    ):
        template = template.replace(source, target)
    return template + "\nCopy the original text and its index for every matched unit."


def passage_prompt(template, han, vi):
    source, target = ("\n".join(f"§{i}§ {r['text']}" for i, r in enumerate(rows))
                      for rows in (han, vi))
    return template.format(arabic_text=source, english_text=target)


def prompts(documents, template):
    print("Process each passage independently. Return one JSON object keyed by passage ID, "
          "with the requested alignment array for each passage. "
          "Copy the original text and its index for every matched unit.")
    for passage, (han, vi) in documents.items():
        print(f"\nPassage {passage}\n" + passage_prompt(template, han, vi))


def gemini_key(key_file):
    if key_file is None:
        for name in KEY_NAMES:
            if key := os.environ.get(name, "").strip():
                return key
        key_file = MODEL_DIR.parent / ".env"
        if not key_file.is_file():
            return ""
    key_file = key_file.expanduser()
    content = key_file.read_text(encoding="utf-8-sig")
    if key_file.name != ".env":
        return content.strip()
    values = {}
    for line in content.splitlines():
        name, separator, value = line.strip().removeprefix("export ").partition("=")
        if separator and (name := name.strip()) in KEY_NAMES:
            tokens = shlex.split(value, comments=True)
            if len(tokens) == 1:
                values[name] = tokens[0].strip()
    return next((values[name] for name in KEY_NAMES if values.get(name)), "")


def gemini_align(prompt, model, key, tls_context):
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    request = Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{quote(model, safe='')}:generateContent",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60, context=tls_context) as reply:
                result = json.load(reply)
            break
        except HTTPError as exc:
            if attempt == 2 or exc.code not in {429, 500, 502, 503, 504}:
                raise RuntimeError(f"Gemini API returned HTTP {exc.code}") from None
            delay = exc.headers.get("Retry-After", "")
            sleep(min(55, int(delay)) if delay.isdigit() else 2 ** (attempt + 1))
        except (URLError, TimeoutError) as exc:
            raise RuntimeError(f"Could not reach Gemini API: {exc}") from None

    candidates = result.get("candidates") or []
    if not candidates:
        reason = result.get("promptFeedback", {}).get("blockReason", "no candidate")
        raise RuntimeError(f"Gemini could not return an alignment ({reason})")
    candidate = candidates[0]
    if candidate.get("finishReason") != "STOP":
        raise RuntimeError(f"Gemini response did not finish: {candidate.get('finishReason', 'unknown')}")
    text = "".join(part.get("text", "") for part in candidate.get("content", {}).get("parts", [])
                   if not part.get("thought"))
    pairs = json.loads(text)
    if not isinstance(pairs, list) or any(
        not isinstance(pair, dict) or any(not isinstance(pair.get(field), str) for field in (HAN_KEY, VI_KEY))
        for pair in pairs
    ):
        raise ValueError("Gemini response must be a JSON array of indexed bilingual pairs")
    return pairs, result.get("modelVersion") or model


def gold_by_passage(documents):
    reference = read_jsonl("gold-strict.jsonl")
    if {row["passage_id"] for row in reference} != set(documents):
        raise ValueError("gold-strict.jsonl must cover exactly the input passages")
    gold = {}
    for passage, (han, vi) in documents.items():
        h_idx, v_idx = ({row["id"]: i for i, row in enumerate(rows)} for rows in (han, vi))
        gold[passage] = [
            ([h_idx[h] for h in row["han_ids"]], [v_idx[v] for v in row["vi_ids"]])
            for row in reference if row["passage_id"] == passage
        ]
    return gold


def score(documents, responses, models, gold_by_document, output):
    sys.path.insert(0, str(UPSTREAM))
    from llmalign.eval import score_multiple
    from llmalign.ladderconverter import create_master_ladder_alignment, extract_numbers

    if set(responses) != set(documents):
        raise ValueError("Response must contain every passage exactly once")
    gold_ladders, predicted_ladders, predictions = [], [], []
    multi_matches = multi_total = 0
    for passage, (han, vi) in documents.items():
        gold = gold_by_document[passage]
        pairs = [{"Arabic Sentence": row[HAN_KEY], "English Sentence": row[VI_KEY]}
                 for row in responses[passage]]
        for pair in pairs:
            for key, rows in (("Arabic Sentence", han), ("English Sentence", vi)):
                if any(i >= len(rows) for i in extract_numbers(pair[key])):
                    raise ValueError(f"{passage}: index outside input in {key}")
        with redirect_stdout(io.StringIO()):
            predicted = create_master_ladder_alignment(
                passage, pairs, [r["text"] for r in han], [r["text"] for r in vi]
            )
        gold_ladders.append(gold)
        predicted_ladders.append(predicted)
        for h, v in predicted:
            predictions.append({"passage_id": passage, "han_ids": [han[i]["id"] for i in h],
                                "vi_ids": [vi[i]["id"] for i in v], "model": models[passage]})
        hard = [(h, v) for h, v in gold if (len(h), len(v)) != (1, 1)]
        multi_matches += sum((h, v) in predicted for h, v in hard)
        multi_total += len(hard)

    results = score_multiple(gold_ladders, predicted_ladders)
    write_jsonl(output, predictions)
    print(json.dumps({**{key: float(value) for key, value in results.items() if key.endswith("_strict")},
                      "multi_matches": multi_matches, "multi_total": multi_total}))


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--responses", type=Path, help="Score JSON from the printed AlignAR prompt")
    mode.add_argument("--gemini", action="store_true", help="Run Gemini on each passage and score")
    parser.add_argument("--model", help=f"Model ID (Gemini default: {GEMINI_MODEL})")
    parser.add_argument("--key-file", type=Path, help="Optional .env or private API key file")
    args = parser.parse_args()
    han, vi = (read_jsonl(name) for name in ("han.jsonl", "vi.jsonl"))
    documents = {
        passage: tuple([row for row in side if row["passage_id"] == passage] for side in (han, vi))
        for passage in dict.fromkeys(row["passage_id"] for row in han)
    }
    if args.key_file and not args.gemini:
        parser.error("--key-file requires --gemini")
    if not (args.responses or args.gemini):
        prompts(documents, prompt_template())
        return

    dependencies = ["numpy", "json5", "fuzzywuzzy"]
    if args.gemini:
        dependencies.append("certifi")
    missing = [name for name in dependencies if find_spec(name) is None]
    if missing:
        parser.error("Install the scorer dependencies with: python -m pip install -r model/requirements.txt")
    gold = gold_by_passage(documents)
    if args.gemini:
        import certifi

        try:
            key = gemini_key(args.key_file)
        except (OSError, ValueError):
            parser.error("Could not read the Gemini API key file")
        if not key:
            parser.error("Set GEMINI_API_KEY in the environment or project .env, or pass --key-file")
        model = args.model or GEMINI_MODEL
        responses, versions = {}, {}
        template = prompt_template()
        tls_context = ssl.create_default_context()
        tls_context.load_verify_locations(cafile=certifi.where())
        for passage, (han, vi) in documents.items():
            print(f"Gemini: {passage}", file=sys.stderr, flush=True)
            try:
                responses[passage], versions[passage] = gemini_align(
                    passage_prompt(template, han, vi), model, key, tls_context
                )
            except (ValueError, RuntimeError) as exc:
                parser.exit(1, f"{passage}: {exc}\n")
        score(documents, responses, versions, gold, "pred-alignar-gemini.jsonl")
    else:
        if not args.model:
            parser.error("--responses requires --model")
        responses = json.loads(args.responses.read_text(encoding="utf-8"))
        score(documents, responses, dict.fromkeys(documents, args.model), gold, "pred-alignar.jsonl")


if __name__ == "__main__":
    main()
