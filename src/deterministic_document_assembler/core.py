"""Deterministic UTF-8 Markdown assembly with integrity receipts."""
import hashlib
import json
from pathlib import Path, PurePosixPath

MAX_FILES = 1000
MAX_SOURCE_BYTES = 16 * 1024 * 1024
MAX_OUTPUT_BYTES = 64 * 1024 * 1024


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def assemble(manifest: Path, root: Path) -> tuple[bytes, dict]:
    if manifest.stat().st_size > 1024 * 1024:
        raise ValueError("Manifest exceeds 1 MiB")
    spec = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or set(spec) != {"files", "separator"}:
        raise ValueError("Manifest must contain only files and separator")
    files, separator = spec["files"], spec["separator"]
    if not isinstance(files, list) or not 0 < len(files) <= MAX_FILES or not isinstance(separator, str):
        raise ValueError("Invalid manifest fields or too many files")
    separator_bytes = separator.encode("utf-8")
    if len(separator_bytes) > 65536:
        raise ValueError("Separator exceeds 64 KiB")
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Source root must be a real directory")
    base = root.resolve(strict=True)
    parts, receipts, total = [], [], 0
    for filename in files:
        if not isinstance(filename, str) or not filename or "\\" in filename or "\x00" in filename:
            raise ValueError("Invalid source filename")
        rel = PurePosixPath(filename)
        if rel.is_absolute() or any(p in ("", ".", "..") for p in filename.split("/")) or rel.suffix.lower() != ".md":
            raise ValueError("Only relative Markdown paths without traversal are supported")
        candidate = base
        for part in rel.parts:
            candidate = candidate / part
            if candidate.is_symlink():
                raise ValueError("Symlinks are not allowed")
        resolved = candidate.resolve(strict=True)
        if not resolved.is_relative_to(base) or not resolved.is_file():
            raise ValueError("Source outside root or not a file")
        with resolved.open("rb") as stream:
            data = stream.read(MAX_SOURCE_BYTES + 1)
        if len(data) > MAX_SOURCE_BYTES:
            raise ValueError("Source exceeds 16 MiB")
        data.decode("utf-8", errors="strict")
        total += len(data) + (len(separator_bytes) if parts else 0)
        if total > MAX_OUTPUT_BYTES:
            raise ValueError("Output exceeds 64 MiB")
        parts.append(data)
        receipts.append({"file": filename, "bytes": len(data), "sha256": sha256(data)})
    output = separator_bytes.join(parts)
    return output, {"sources": receipts, "output_sha256": sha256(output), "output_bytes": len(output)}
