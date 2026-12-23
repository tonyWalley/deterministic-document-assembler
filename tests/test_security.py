import json
import subprocess
import sys
import pytest
from deterministic_document_assembler.core import assemble
from deterministic_document_assembler.__main__ import write_new_file


def manifest(tmp_path, files, separator=""):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps({"files": files, "separator": separator}), encoding="utf-8")
    return path


@pytest.mark.parametrize("name", ["../secret.md", "sub/../secret.md", "/tmp/file.md", "sub\\file.md", "x.txt", "", "./a.md", "a//b.md"])
def test_invalid_paths(tmp_path, name):
    with pytest.raises(ValueError):
        assemble(manifest(tmp_path, [name]), tmp_path)


@pytest.mark.parametrize("files", [[], "a.md", [42], [None]])
def test_invalid_file_lists(tmp_path, files):
    with pytest.raises(ValueError):
        assemble(manifest(tmp_path, files), tmp_path)


def test_nested_symlink_rejected(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    (real / "file.md").write_text("safe")
    (tmp_path / "alias").symlink_to(real, target_is_directory=True)
    with pytest.raises(ValueError):
        assemble(manifest(tmp_path, ["alias/file.md"]), tmp_path)


def test_non_utf8_rejected(tmp_path):
    (tmp_path / "bad.md").write_bytes(b"\xff")
    with pytest.raises(UnicodeDecodeError):
        assemble(manifest(tmp_path, ["bad.md"]), tmp_path)


def test_repeatable_output(tmp_path):
    (tmp_path / "a.md").write_bytes(b"# Heading\r\n")
    m = manifest(tmp_path, ["a.md"])
    assert assemble(m, tmp_path) == assemble(m, tmp_path)


def test_cli_refuses_existing_output(tmp_path):
    (tmp_path / "a.md").write_text("hello")
    m = manifest(tmp_path, ["a.md"])
    out = tmp_path / "out.md"
    out.write_text("existing")
    result = subprocess.run([sys.executable, "-m", "deterministic_document_assembler", "--manifest", str(m), "--root", str(tmp_path), "--output", str(out)], capture_output=True, text=True)
    assert result.returncode != 0
    assert out.read_text() == "existing"


def test_atomic_writer_creates_complete_file(tmp_path):
    out = tmp_path / "assembled.md"
    write_new_file(out, b"complete")
    assert out.read_bytes() == b"complete"
    assert not list(tmp_path.glob(".dda-*"))


def test_atomic_writer_preserves_existing_file(tmp_path):
    out = tmp_path / "assembled.md"
    out.write_bytes(b"original")
    with pytest.raises(FileExistsError):
        write_new_file(out, b"replacement")
    assert out.read_bytes() == b"original"
    assert not list(tmp_path.glob(".dda-*"))


def test_source_size_limit(tmp_path):
    from deterministic_document_assembler.core import MAX_SOURCE_BYTES
    (tmp_path / "big.md").write_bytes(b"x" * (MAX_SOURCE_BYTES + 1))
    with pytest.raises(ValueError, match="16 MiB"):
        assemble(manifest(tmp_path, ["big.md"]), tmp_path)


def test_separator_limit(tmp_path):
    (tmp_path / "a.md").write_text("x")
    with pytest.raises(ValueError, match="Separator"):
        assemble(manifest(tmp_path, ["a.md"], "x" * 65537), tmp_path)
