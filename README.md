# Deterministic Document Assembler

A generic Python 3.11+ tool for assembling UTF-8 Markdown files in a declared order, with SHA-256 integrity receipts.

**Status:** private development preview. This repository is not yet licensed or approved for public release.

## Install

```sh
python -m pip install -e .
```

## Example

```sh
deterministic-document-assembler --manifest examples/manifest.json --root examples --output assembled.md
```

Or run `python -m deterministic_document_assembler` with the same arguments. The command creates `assembled.md` and prints a JSON receipt containing the source filenames, byte sizes, SHA-256 hashes, and output hash. It refuses to overwrite an existing file.

A manifest contains exactly `files` (a nonempty list of relative Markdown paths) and `separator` (a string). See `examples/manifest.json`.

## Development

```sh
python -m pip install -e . pytest build
python -m pytest -q
python -m build
```

## Security and limitations

The assembler rejects path traversal and symlinked source components and validates UTF-8. Do not run against source directories concurrently writable by an untrusted process. There are no input-size limits, and an interrupted output write can leave a partial file. See `docs/SECURITY.md`.

This is a small standalone implementation, not the full private Project Incubator UPAE engine. No license or redistribution permission has yet been granted.
