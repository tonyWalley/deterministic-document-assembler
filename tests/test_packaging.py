import importlib.metadata
from deterministic_document_assembler.__main__ import main


def test_installed_metadata():
    assert importlib.metadata.version("deterministic-document-assembler") == "0.1.0"


def test_cli_entrypoint_available():
    assert callable(main)
