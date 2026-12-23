"""Command-line entry point; never overwrites existing output."""
import argparse
import json
import os
from pathlib import Path
from .core import assemble


def main():
    parser = argparse.ArgumentParser(description="Assemble Markdown files deterministically")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output, receipt = assemble(args.manifest, args.root)
    # Exclusive creation prevents accidental replacement even if another process
    # creates the output between validation and opening the file.
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(output)
            stream.flush()
            os.fsync(stream.fileno())
    except BaseException:
        args.output.unlink(missing_ok=True)
        raise
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
