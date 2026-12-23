import json
import pytest
from deterministic_document_assembler.core import assemble, sha256


def test_assemble(tmp_path):
    (tmp_path / "a.md").write_text("hello", encoding="utf-8")
    (tmp_path / "b.md").write_text("world", encoding="utf-8")
    m = tmp_path / "manifest.json"
    m.write_text(json.dumps({"files": ["a.md", "b.md"], "separator": "\n"}))
    data, receipt = assemble(m, tmp_path)
    assert data == b"hello\nworld"
    assert receipt["output_sha256"] == sha256(data)
    assert len(receipt["sources"]) == 2


def test_reject_traversal(tmp_path):
    m = tmp_path / "manifest.json"
    m.write_text(json.dumps({"files": ["../secret.md"], "separator": ""}))
    with pytest.raises(ValueError):
        assemble(m, tmp_path)


def test_reject_symlink(tmp_path):
    (tmp_path / "a.md").write_text("hello")
    (tmp_path / "link.md").symlink_to(tmp_path / "a.md")
    m = tmp_path / "manifest.json"
    m.write_text(json.dumps({"files": ["link.md"], "separator": ""}))
    with pytest.raises(ValueError):
        assemble(m, tmp_path)


def test_reject_extra_manifest_fields(tmp_path):
    m = tmp_path / "manifest.json"
    m.write_text(json.dumps({"files": ["a.md"], "separator": "", "command": "evil"}))
    with pytest.raises(ValueError):
        assemble(m, tmp_path)
