"""Fetch the public NomNaOCR archive using Kaggle's streamable HTTP MCP tool."""
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile

SERVER = "https://www.kaggle.com/mcp"
ARCHIVE = Path("data/raw/nomnaocr.zip")


def rpc(identifier, method, params):
    message = {"jsonrpc": "2.0", "id": identifier, "method": method, "params": params}
    body = subprocess.check_output([
        "curl", "-fsS", "--max-time", "60", "-H", "Content-Type: application/json",
        "-H", "Accept: application/json, text/event-stream", "-d", json.dumps(message), SERVER,
    ], text=True)
    for line in body.splitlines():
        if line.startswith("data:"):
            result = json.loads(line[5:])
            if result.get("id") == identifier:
                if "error" in result or result["result"].get("isError"):
                    raise RuntimeError(f"Kaggle MCP failed at {method}")
                return result["result"]
    raise ValueError("Missing MCP response")


def main():
    if ARCHIVE.exists():
        with ZipFile(ARCHIVE) as archive:
            print(f"{ARCHIVE}: {len(archive.infolist())} entries")
        return
    rpc(1, "initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
        "clientInfo": {"name": "nomnaocr-baseline", "version": "1.0"}})
    reply = rpc(2, "tools/call", {"name": "download_dataset", "arguments": {"request": {
        "ownerSlug": "quandang", "datasetSlug": "nomnaocr"}}})
    url = json.loads(reply["content"][0]["text"])["url"]
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    partial = ARCHIVE.with_suffix(".zip.part")
    subprocess.run(["curl", "-fLsS", "--retry", "4", "-C", "-", "-o", str(partial), url], check=True)
    with ZipFile(partial) as archive:
        if archive.testzip() is not None:
            raise ValueError("Archive failed CRC verification")
    partial.replace(ARCHIVE)


if __name__ == "__main__":
    main()
