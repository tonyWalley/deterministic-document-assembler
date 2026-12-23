"""Command-line entry point."""
import argparse
import json
from pathlib import Path
from .core import assemble


def main():
    parser = argparse.ArgumentParser(description="Assemble Markdown files deterministically")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output, receipt = assemble(args.manifest, args.root)
    if args.output.exists():
        parser.error("Output already exists; refusing to overwrite")
    args.output.write_bytes(output)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
