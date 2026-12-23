# Security model and limitations

The manifest is data, never executable code. Sources must be UTF-8 Markdown files below the source root. Absolute paths, parent traversal, symlinked source components, and non-Markdown extensions are rejected. Source files are limited to 16 MiB each, assembled output to 64 MiB, manifest to 1 MiB, and file count to 1000.

Output is written and synced to a temporary file in the destination directory, then hard-linked into the final name. This prevents overwriting an existing destination and avoids publishing a partially written output. It requires filesystem hard-link support and can leave an orphan temporary file if the process is terminated unexpectedly before cleanup.

This is not a security sandbox against a malicious process that can concurrently mutate the source directory. Between path validation and reading, another process may replace source files (TOCTOU). Do not process attacker-controlled, concurrently writable directories. Resource limits constrain in-memory size but do not protect against every denial-of-service scenario. No cryptographic signatures or authenticated provenance are provided.

Before public release: review repository history, dependencies, ownership, package build, and release provenance. Do not add internal manifests, credentials, customer documents, or production deployment configuration.
