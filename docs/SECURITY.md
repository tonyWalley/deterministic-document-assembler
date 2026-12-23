# Security model and limitations

The manifest is data, never executable code. Sources must be UTF-8 Markdown files below a registered root. Absolute paths, parent traversal, symlinked source components, and non-Markdown extensions are rejected. Outputs use exclusive file creation, so existing files are not overwritten.

This is not a security sandbox against a malicious process that can concurrently mutate the source directory. Between path validation and reading, a separate process may replace files (TOCTOU). Do not process attacker-controlled, concurrently writable directories. Input sizes and document counts are currently unbounded; apply resource limits when processing untrusted documents. Output writes are exclusive but not atomic across crashes; an interrupted write can leave a partial file. No cryptographic signatures or authenticated provenance are provided.

Before public release: review repository history, dependencies, ownership, package build, and release provenance. Do not add real internal manifests, credentials, customer documents, or production deployment configuration.
