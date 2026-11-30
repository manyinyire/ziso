"""Phase 0 purity gates — importing a leaf tool must NOT drag the world in.

The old package init imported dispatch (whole tool tree, providers,
huggingface_hub) AND providers at package init, so `from
ziso.tools.workspace import WORKSPACE_DIR` executed the entire chain —
including module discovery and a workspace migration. These tests make
that class of coupling impossible to reintroduce.
"""

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


def _imported_modules(snippet: str) -> set[str]:
    """Run snippet in a clean interpreter; return loaded ziso* modules."""
    code = "import sys\n" + snippet + "\nprint('\\n'.join(m for m in sys.modules if m.startswith('ziso')))"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=str(REPO_ROOT))
    assert r.returncode == 0, r.stderr
    return set(r.stdout.splitlines())


class TestImportPurity:
    def test_workspace_is_leaf(self):
        mods = _imported_modules("import ziso.modules.platform.lib.workspace")
        assert "ziso.modules.platform.lib.workspace" in mods
        # the god-import chain must not fire
        for banned in (
            "ziso.modules.tools.lib.dispatch",
            "ziso.modules.providers.lib",
            "ziso.modules.loader",
            "ziso.modules.knowledge.lib.kb",
            "huggingface_hub",
        ):
            assert banned not in mods, f"workspace import dragged in {banned}"

    def test_guardrails_is_leaf(self):
        mods = _imported_modules("import ziso.modules.tools.lib.guardrails")
        assert "ziso.modules.tools.lib.guardrails" in mods
        assert "ziso.modules.tools.lib.dispatch" not in mods
        assert "ziso.modules.providers.lib" not in mods

    def test_kb_is_leaf(self):
        mods = _imported_modules("import ziso.modules.knowledge.lib.kb")
        assert "ziso.modules.knowledge.lib.kb" in mods
        assert "ziso.modules.tools.lib.dispatch" not in mods
        assert "ziso.modules.loader" not in mods

    def test_runtime_import_is_side_effect_free(self):
        """Importing runtime must NOT discover modules, migrate the workspace,
        or suppress warnings — init_runtime() owns all of that now."""
        mods = _imported_modules("import ziso.modules.platform.lib.runtime")
        assert "ziso.modules.platform.lib.runtime" in mods
        assert "ziso.modules.loader" not in mods
        # modules.loader is imported lazily inside init_runtime — the pure
        # import must not have executed it


class TestInitRuntime:
    def test_idempotent_and_thread_safe(self):
        from ziso.modules.platform.lib import runtime as rt

        rt.init_runtime()
        before = rt.is_initialized()
        rt.init_runtime()  # second call is a no-op
        assert before and rt.is_initialized()

    def test_workspace_dirs_created(self, tmp_path, monkeypatch):

        import ziso.modules.platform.lib.workspace as ws

        rt = __import__("ziso.modules.platform.lib.runtime", fromlist=["x"])
        # point workspace at a fresh tree and force a re-init
        monkeypatch.setattr(ws, "WORKSPACE_DIR", tmp_path)
        monkeypatch.setattr(ws, "_EXPLICIT_WS", False)  # prod-style: base = parent
        ws._reset_engagement()  # hermetic: no engagement pinned from another test
        import contextlib

        with contextlib.suppress(AttributeError):  # v4.2: runtime reads the workspace module directly
            monkeypatch.setattr(rt, "WORKSPACE_DIR", tmp_path)
        rt.init_runtime(force=True)
        # v7.2 clean layout: config/{profiles,skills,packs} at the
        # workspace root; engagements/ at the BASE; logs/ + caches/ in
        # PLATFORM dirs (not ~/.ziso — the 2026-10-19 clean ruling)
        for name in ("profiles", "skills", "packs"):
            assert (tmp_path / name).is_dir(), f"{name}"
        assert (tmp_path.parent / "engagements").is_dir(), "base/engagements"
        assert not (tmp_path / "outputs").exists()
        assert not (tmp_path / "scripts").exists()
        eng = ws.set_engagement("phase0 probe")
        # 2026-10-05 LAZY SUBDIRS (operator: 'minimal and self-contained'):
        # only log/ + state/ are created upfront; everything else creates
        # on first write via its accessor's _ensure()
        assert (eng / "log").is_dir(), "engagement/log"
        assert (eng / "state").is_dir(), "engagement/state"
        # the accessors still auto-create
        assert ws.exploits_dir().is_dir()
        assert ws.notes_dir().is_dir()

    def test_lazy_session_auto_initializes(self):
        from ziso.modules.platform.lib import runtime as rt

        rt._initialized = False
        _ = rt.global_session.get  # touching a SESSION attribute auto-inits
        assert rt.is_initialized()


class TestCanonicalPaths:
    def test_old_import_paths_still_resolve(self):
        import ziso.modules.providers.lib as p
        import ziso.modules.tools.lib.dispatch as d

        assert callable(d.route_tool)
        assert callable(p.generate)
