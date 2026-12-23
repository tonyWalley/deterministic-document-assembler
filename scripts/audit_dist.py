"""Validate release distributions without publishing them."""
from pathlib import Path
import tarfile
import zipfile

FORBIDDEN = (".env", ".pem", ".key", "credentials", "__pycache__", ".git/")
REQUIRED = ("LICENSE", "README.md", "src/deterministic_document_assembler/core.py")


def audit():
    wheels = list(Path("dist").glob("*.whl"))
    sdists = list(Path("dist").glob("*.tar.gz"))
    assert len(wheels) == len(sdists) == 1, "Expected exactly one wheel and sdist"
    with tarfile.open(sdists[0], "r:gz") as archive:
        names = [m.name for m in archive.getmembers() if m.isfile()]
        for item in REQUIRED:
            assert any(name.endswith("/" + item) for name in names), item
        assert not any(any(term in name.lower() for term in FORBIDDEN) for name in names)
    with zipfile.ZipFile(wheels[0]) as archive:
        names = archive.namelist()
        assert any(name.endswith(".dist-info/METADATA") for name in names)
        assert any(name.endswith(".dist-info/licenses/LICENSE") or name.endswith(".dist-info/LICENSE") for name in names), "Wheel missing license"
        assert any(name.endswith(".dist-info/entry_points.txt") for name in names), "Wheel missing CLI entry point"
        assert not any(any(term in name.lower() for term in FORBIDDEN) for name in names)
    print("Distribution audit passed")


if __name__ == "__main__":
    audit()
