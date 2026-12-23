"""Pure, generic Markdown document assembly with integrity receipts."""
import hashlib
import json
from pathlib import Path


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def assemble(manifest: Path, root: Path) -> tuple[bytes, dict]:
    spec = json.loads(manifest.read_text(encoding="utf-8"))
    if set(spec) != {"files", "separator"} or not isinstance(spec["files"], list) or not spec["files"]:
        raise ValueError("Manifest must contain nonempty files and separator only")
    if not isinstance(spec["separator"], str):
        raise ValueError("Separator must be a string")
    base = root.resolve(strict=True)
    parts, receipts = [], []
    for filename in spec["files"]:
        if not isinstance(filename, str) or not filename or Path(filename).is_absolute() or "\\" in filename:
            raise ValueError("Invalid relative filename")
        rel = Path(filename)
        if any(part in (".", "..") for part in rel.parts) or rel.suffix.lower() != ".md":
            raise ValueError("Only relative Markdown paths are supported")
        path = base / rel
        if path.is_symlink() or any(p.is_symlink() for p in list(path.parents) if p != base and base in p.parents):
            raise ValueError("Symlinks are not allowed")
        resolved = path.resolve(strict=True)
        if not resolved.is_relative_to(base) or not resolved.is_file():
            raise ValueError("Source outside root or not a file")
        data = resolved.read_bytes()
        data.decode("utf-8", errors="strict")
        parts.append(data)
        receipts.append({"file": filename, "bytes": len(data), "sha256": sha256(data)})
    output = spec["separator"].encode("utf-8").join(parts)
    return output, {"sources": receipts, "output_sha256": sha256(output), "output_bytes": len(output)}
