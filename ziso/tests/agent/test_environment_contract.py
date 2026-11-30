"""Environment contract + pack-root alignment (2026-10-20 round 4).

The model learned its jails by bumping into them (the documented
3-iteration sandbox-warning dance) because the prompt's entire
environmental contract was one macOS line. These pins hold the
contract, the v7.2 pack roots, and the coherent /tmp messaging.
"""

import re
from pathlib import Path

import pytest


class TestEnvironmentContract:
    @pytest.mark.parametrize("boxed", [False, True])
    def test_prompt_carries_the_machine_contract(self, monkeypatch, boxed):
        from ziso.modules.agent.lib import environment
        from ziso.modules.agent.lib.prompts.base import build_agent_system_prompt

        monkeypatch.setattr(environment, "in_box", lambda: boxed)
        p = build_agent_system_prompt(
            {"current_phase": "informational", "original_objective": "test https://t.example"}
        )
        assert "@@ENVIRONMENT_CONTRACT@@" not in p
        assert ("ENVIRONMENT — you are INSIDE A BOX" if boxed else "ENVIRONMENT — the host") in p
        assert "NOT in a container" not in p
        if not boxed:
            assert "/var/tmp` is denied" in p
        assert "background=true" in p

    def test_tmp_warning_never_fires_on_var_tmp(self):
        from ziso.modules.tools.lib.terminal import execute_terminal  # noqa: F401 — module import for source check

        src = Path(execute_terminal.__module__.replace(".", "/") + ".py")
        # find the module file via import instead of guessing paths
        import ziso.modules.tools.lib.terminal as term_mod

        src = Path(term_mod.__file__)
        body = src.read_text()
        # the contradictory substring check must be gone
        assert 'if "/tmp" in cmd' not in body
        assert re.search(r'\(\?<!var\)/tmp", cmd', body)  # lookbehind guard present


class TestPackRootsV72:
    def test_default_roots_include_workspace_and_legacy(self):
        from ziso.modules.loader import _default_pack_roots

        roots = _default_pack_roots()
        assert roots[0].name == "modules" and roots[0].parent.name == "ziso"  # vendored first
        joined = [str(r) for r in roots]
        assert any("modules" in j and ".ziso" in j for j in joined[1:])  # user root present
        # legacy fallback survives as a READ root
        assert any(
            j.endswith(Path.home().joinpath(".ziso", "modules").name) and str(Path.home()) in j for j in joined
        )

    def test_write_tool_lands_where_loader_scans(self, tmp_path, monkeypatch):
        from ziso.modules import loader

        user_root = tmp_path / "user_modules"
        monkeypatch.setattr(loader, "PACK_ROOTS", [Path("/nonexistent-vendored"), user_root])
        from ziso.modules.tools.lib.self_improve import write_tool

        code = "def env_probe_tool(**kwargs):\n    return 'ok'\n"
        out = write_tool("env_probe_tool", code)
        assert "REGISTERED" in out
        assert (user_root / "env_probe_tool" / "main.py").exists()
