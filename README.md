# Deterministic Document Assembler

A generic Python 3.11+ tool for assembling UTF-8 Markdown files in a declared order, with SHA-256 integrity receipts.

**Status:** private development preview; public release requires owner approval.

## Install

```sh
python -m pip install -e .
```

## Example

```sh
deterministic-document-assembler --manifest examples/manifest.json --root examples --output assembled.md
```

Or run `python -m deterministic_document_assembler` with the same arguments. The command creates `assembled.md` and prints a JSON receipt containing source filenames, byte sizes, SHA-256 hashes, and output hash. It refuses to overwrite an existing file.

A manifest contains exactly `files` (a nonempty list of relative Markdown paths) and `separator` (a string). See `examples/manifest.json`.

## Development

```sh
python -m pip install -e . pytest build
python -m pytest -q
python -m build
```

## Security and limitations

Path traversal and symlinked source components are rejected; inputs are bounded and validated as UTF-8. Output creation is atomic and refuses to overwrite existing files on filesystems supporting hard links. Do not run against source directories concurrently writable by untrusted processes. See `docs/SECURITY.md`.

This is a standalone implementation, not the full private Project Incubator UPAE engine.

## License

MIT. See [LICENSE](LICENSE). Public distribution is pending explicit owner approval.
