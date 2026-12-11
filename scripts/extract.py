"""Extract the five DVSKTT collections and their corresponding split manifests."""
from hashlib import file_digest
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from download import ARCHIVE

OUTPUT = Path("data/dvsktt")


def main():
    with ZipFile(ARCHIVE) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"CRC mismatch: {bad}")
        for member in archive.infolist():
            path = PurePosixPath(member.filename)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Unsafe archive path: {path}")
            if not path.parts or member.is_dir():
                continue
            if any(part.startswith(("DVSKTT-", "DVSKTT_")) for part in path.parts):
                archive.extract(member, OUTPUT)
            elif len(path.parts) == 2 and path.parts[0] in {"Pages", "Patches"} and path.suffix == ".txt":
                destination = OUTPUT / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, destination.open("wb") as target:
                    target.writelines(line for line in source if line.startswith(b"DVSKTT-"))
        print(f"CRC verified: {len(archive.infolist())} entries")
    with ARCHIVE.open("rb") as source:
        print("SHA-256:", file_digest(source, "sha256").hexdigest())


if __name__ == "__main__":
    main()
