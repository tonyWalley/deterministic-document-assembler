"""Command-line entry point with atomic, no-overwrite output."""
import argparse
import json
import os
import tempfile
from pathlib import Path
from .core import assemble


def write_new_file(output_path: Path, data: bytes) -> None:
    """Write a temporary file and atomically link it to a previously absent path.

    Requires hard-link support on the destination filesystem. A competing creator
    wins without being overwritten. A crash before linking leaves no partial output.
    """
    fd, name = tempfile.mkstemp(prefix=".dda-", suffix=".tmp", dir=output_path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(name, output_path)
    finally:
        os.unlink(name)


def main():
    parser = argparse.ArgumentParser(description="Assemble Markdown files deterministically")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output, receipt = assemble(args.manifest, args.root)
    write_new_file(args.output, output)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
