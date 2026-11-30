"""Phase 4 integration — disabled modules vanish from a REAL boot."""

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
MODULES = REPO / "ziso" / "modules"
SERVER = REPO / "ziso" / "server"  # the split: first-party homes


@pytest.fixture
def isolated_state(tmp_path, monkeypatch):
    from ziso.modules import manager as mgmt

    monkeypatch.setattr(mgmt, "STATE_DIR", tmp_path / ".ziso")
    monkeypatch.setattr(mgmt, "USER_MODULES", tmp_path / ".ziso" / "modules")
    return mgmt
