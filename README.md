# Deterministic Document Assembler

A small, generic Python 3.11+ utility for assembling UTF-8 Markdown documents from an ordered JSON manifest. This repository is **private development work** and is not yet licensed or approved for public release.

## Install and test

```sh
python -m pip install -e . pytest
python -m pytest -q
```

## Run

```sh
python -m deterministic_document_assembler --manifest examples/manifest.json --root examples --output assembled.md
```

The tool writes the assembled Markdown and prints SHA-256 integrity receipts. It refuses to overwrite an existing output. Manifests contain only `files` (a nonempty array of relative `.md` paths) and `separator` (a string).

## Limitations

This is an early standalone implementation, not the complete Project Incubator UPAE engine. It has not undergone full security, portability, concurrency, or release-readiness review. See `RELEASE_CHECKLIST.md`. No license has been granted for redistribution.
