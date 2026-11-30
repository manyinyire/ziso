"""The module-global lint — no NEW hidden state machines (2026-10-30).

The structural disease behind the field bugs: module-level mutable
globals (_THIS, _THAT) each carry a private state machine with private
guards; every guard is another place to be wrong. The count at freeze
time: 137 (many are legitimate constant tables — pattern lists, maps —
which is why they are FROZEN, not banned).

THE RULE: state that must survive a turn belongs in the graph state
store (registered key, one owner). A new module-level mutable in the
agent/tools/redteam trees fails this test — move it to the state store
or make it a frozen constant (tuple, not list).
"""

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
TREES = ["ziso/server/agent", "ziso/server/tools", "ziso/server/redteam"]


def _module_mutables(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []
    out = []
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            ann = ast.unparse(node.annotation) if node.annotation else ""
            if any(m in ann for m in ("list", "dict", "set", "List", "Dict", "Set")):
                out.append(node.target.id)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    v = node.value
                    if isinstance(v, (ast.List, ast.Dict, ast.Set)) or (
                        isinstance(v, ast.Call) and getattr(v.func, "id", "") in ("list", "dict", "set", "defaultdict")
                    ):
                        out.append(t.id)
    return out


def _current() -> set[str]:
    found = set()
    for tree in TREES:
        for p in (REPO / tree).rglob("*.py"):
            if p.name.startswith("._"):
                continue
            for name in _module_mutables(p):
                found.add(f"{p.relative_to(REPO).as_posix()}:{name}")
    return found


# frozen at the 2026-10-30 boundary — SHRINK it when you can, never grow it
BASELINE = {
    "ziso/server/agent/lib/cheatsheet.py:_cache",
    "ziso/server/agent/lib/contamination_scrub.py:_CRED_PATTERNS",
    "ziso/server/agent/lib/contamination_scrub.py:_DEAD_MARKERS",
    "ziso/server/agent/lib/context_distill.py:_SECRET_RES",
    "ziso/server/agent/lib/drive_bandit.py:DEFAULT_POLICY",
    "ziso/server/agent/lib/engagement.py:DEFAULT_SCHEMA",
    "ziso/server/agent/lib/epistemic.py:_STOPWORDS",
    "ziso/server/agent/lib/epistemic.py:_SURPRISE_PATTERNS",
    "ziso/server/agent/lib/landscape.py:_GENERIC_FAMILIES",
    "ziso/server/agent/lib/landscape.py:_KNOWN_FAMILIES",
    "ziso/server/agent/lib/librarian.py:_PATTERNS",
    "ziso/server/agent/lib/librarian.py:_UI_PUBLISH_COUNT",
    "ziso/server/agent/lib/loop_detection.py:_LAST_OUTPUTS",
    "ziso/server/agent/lib/mesh.py:_BAD_HELLO_PIDS",
    "ziso/server/agent/lib/mesh.py:_node",
    "ziso/server/agent/lib/mesh.py:_peers",
    "ziso/server/agent/lib/mesh.py:_tail_state",
    "ziso/server/agent/lib/mode_governor.py:_SKILL_HINTS",
    "ziso/server/agent/lib/mode_governor.py:_SURFACE_PATTERNS",
    "ziso/server/agent/lib/nodes/subagent_node.py:_FIRETEAMS",
    "ziso/server/agent/lib/nodes/subagent_node.py:_RECENT_TASKS",
    "ziso/server/agent/lib/nodes/subagent_node.py:_SCOPE_KEYWORDS",
    "ziso/server/agent/lib/nodes/subagent_node.py:_TEAM_ARCHIVE",
    "ziso/server/agent/lib/observation/__init__.py:_OBSERVATIONS",
    "ziso/server/agent/lib/profiles.py:DEFAULT_RULES",
    "ziso/server/agent/lib/profiles.py:DEFAULT_SOULS",
    "ziso/server/agent/lib/profiles.py:PROFILES",
    "ziso/server/agent/lib/prompts/tool_registry.py:PHASE_TOOLS",
    "ziso/server/agent/lib/prompts/tool_registry.py:TOOL_REGISTRY",
    "ziso/server/agent/lib/prompts/tool_registry.py:_ALL_TOOLS",
    "ziso/server/agent/lib/reflex/__init__.py:__all__",
    "ziso/server/agent/lib/reflex/chain_composer.py:_PENDING_HANDOFF",
    "ziso/server/agent/lib/reflex/core/client.py:DEFAULTS",
    "ziso/server/agent/lib/reflex/core/client.py:STATS",
    "ziso/server/agent/lib/reflex/core/client.py:_LAYA_AGENT",
    "ziso/server/agent/lib/reflex/core/features.py:RECON_TOOLS",
    "ziso/server/agent/lib/reflex/core/questions.py:_QUESTIONS",
    "ziso/server/agent/lib/reflex/drifter/__init__.py:__all__",
    "ziso/server/agent/lib/reflex/oracle/__init__.py:__all__",
    "ziso/server/agent/lib/reflex/supervisor/__init__.py:__all__",
    "ziso/server/agent/lib/reflex/supervisor/verdict.py:_GROUNDS",
    "ziso/server/agent/lib/skills/loader.py:SKILL_MAP",
    "ziso/server/agent/lib/state.py:GRAPH_LABELS",
    "ziso/server/agent/lib/state.py:GRAPH_RELATIONSHIPS",
    "ziso/server/agent/lib/state.py:_PRIORITY_SYNONYMS",
    "ziso/server/agent/lib/supervisor.py:PARALLEL_LIMITS",
    "ziso/server/agent/lib/supervisor.py:PHASE_TRANSITIONS",
    "ziso/server/agent/lib/supervisor.py:RETRY_POLICY",
    "ziso/server/agent/lib/supervisor.py:TACTICAL_FOLLOWUPS",
    "ziso/server/agent/lib/supervisor.py:_INJECTION_TOOLS",
    "ziso/server/agent/lib/supervisor.py:_INTERVENTION_STATE",
    "ziso/server/agent/lib/supervisor.py:_PAYLOAD_FAMILIES",
    "ziso/server/agent/lib/supervisor.py:_TACTICAL_COOLDOWN",
    "ziso/server/agent/lib/supervisor.py:_last_fired",
    "ziso/server/agent/lib/target_board.py:_CRED_RES",
    "ziso/server/agent/lib/verify.py:_RECIPES",
    "ziso/server/agent/lib/verify.py:_RECIPE_ALIASES",
    "ziso/server/agent/lib/vuln_agents/__init__.py:PROFILES",
    "ziso/server/agent/lib/weaponization.py:CLASS_WEIGHTS",
    "ziso/server/agent/lib/weaponization.py:_SCENARIO_PATTERNS",
    "ziso/server/agent/lib/weaponization.py:_SEVERITY_WEIGHTS",
    "ziso/server/agent/lib/weaponizer.py:PLAYBOOKS",
    "ziso/server/agent/lib/weaponizer.py:_DEFAULT_PLAYBOOK",
    "ziso/server/redteam/lib/intel/drift_analyser.py:_PATTERN_LABELS",
    "ziso/server/redteam/lib/intel/kg_backend.py:_BACKEND_CACHE",
    "ziso/server/redteam/lib/intel/kg_backend.py:_ENV_CACHE",
    "ziso/server/redteam/lib/intel/oracle.py:_SEVERITY_RANK",
    "ziso/server/redteam/lib/intel/oracle.py:_SIGNAL_CVSS",
    "ziso/server/redteam/lib/redteamer.py:_LIVE_AGENT_STATE",
    "ziso/server/tools/lib/ai_env.py:_TOOL_CATEGORIES",
    "ziso/server/tools/lib/attack_scripts.py:_LISTENERS",
    "ziso/server/tools/lib/audit_trail.py:_last_flush",
    "ziso/server/tools/lib/audit_trail.py:_locks",
    "ziso/server/tools/lib/audit_trail.py:_trails",
    "ziso/server/tools/lib/availability.py:_IMPORT_ALIASES",
    "ziso/server/tools/lib/availability.py:_INSTALL",
    "ziso/server/tools/lib/availability.py:_WHICH_ALIASES",
    "ziso/server/tools/lib/bbp_report.py:_CWE_MAP",
    "ziso/server/tools/lib/bbp_report.py:_IMPACT_MAP",
    "ziso/server/tools/lib/bbp_report.py:_REMEDIATION_MAP",
    "ziso/server/tools/lib/code_harness.py:_LANG_DEFAULT_RUN",
    "ziso/server/tools/lib/coverage.py:_NOTES",
    "ziso/server/tools/lib/dispatch.py:_FALLBACKS",
    "ziso/server/tools/lib/dispatch.py:_FETCHED_AUTH_TARGETS",
    "ziso/server/tools/lib/dispatch.py:_REPEAT_STATE",
    "ziso/server/tools/lib/dispatch.py:_TOOL_ALTERNATIVES",
    "ziso/server/tools/lib/dispatch.py:_TOOL_DESC_CACHE",
    "ziso/server/tools/lib/dispatch.py:__all__",
    "ziso/server/tools/lib/ensure_tools.py:_TOOLCHAIN",
    "ziso/server/tools/lib/exploit_catalog.py:_DIFFERENTIAL_CLASSES",
    "ziso/server/tools/lib/exploit_catalog.py:_ECHO_COMMANDS",
    "ziso/server/tools/lib/exploit_catalog.py:_SEVERITY_LADDER",
    "ziso/server/tools/lib/guardrails.py:_BLOCKED_PATTERNS",
    "ziso/server/tools/lib/guardrails.py:_OPERATOR_OVERRIDE",
    "ziso/server/tools/lib/http_replay.py:_BUDGET",
    "ziso/server/tools/lib/http_replay.py:_CREDENTIALS",
    "ziso/server/tools/lib/http_replay.py:_ERROR_SIGS",
    "ziso/server/tools/lib/http_replay.py:_LAST_SEND",
    "ziso/server/tools/lib/http_replay.py:_LIMITER",
    "ziso/server/tools/lib/inject_probe.py:_CMD_FORMS",
    "ziso/server/tools/lib/inject_probe.py:_LFI_SHAPES",
    "ziso/server/tools/lib/inject_probe.py:_LFI_TARGETS",
    "ziso/server/tools/lib/inject_probe.py:_SQLI_BOOL_PAIRS",
    "ziso/server/tools/lib/inject_probe.py:_SQLI_ERRORS",
    "ziso/server/tools/lib/inject_probe.py:_SSTI_SYNTAXES",
    "ziso/server/tools/lib/inject_probe.py:_XSS_TAGS",
    "ziso/server/tools/lib/inject_probe.py:_XSS_WEAPONS",
    "ziso/server/tools/lib/job_registry.py:_drained",
    "ziso/server/tools/lib/job_registry.py:_jobs",
    "ziso/server/tools/lib/js_tools.py:SECRET_RES",
    "ziso/server/tools/lib/modes.py:_GUARDRAIL_BLOCKED_BINARIES",
    "ziso/server/tools/lib/modes.py:_HITL_ALLOWED_BINARIES",
    "ziso/server/tools/lib/modes.py:_HITL_ALLOWED_TOOLS",
    "ziso/server/tools/lib/module_sdk.py:_MANIFEST_TEMPLATE",
    "ziso/server/tools/lib/payload_generator.py:PAYLOAD_DB",
    "ziso/server/tools/lib/rate_limit_detector.py:_tracker",
    "ziso/server/tools/lib/recipes.py:BUILT_IN_RECIPES",
    "ziso/server/tools/lib/report_exporter.py:_REMEDIATION",
    "ziso/server/tools/lib/report_templates.py:_LANG",
    "ziso/server/tools/lib/self_config.py:ALLOWLIST",
    "ziso/server/tools/lib/self_config.py:_HOLDER",
    "ziso/server/tools/lib/services.py:_cache",
    "ziso/server/tools/lib/services.py:_producers",
    "ziso/server/tools/lib/session_aware.py:USER_AGENTS",
    "ziso/server/tools/lib/session_aware.py:_sessions",
    "ziso/server/tools/lib/shell_session.py:_SESSIONS",
    "ziso/server/tools/lib/sjpack.py:KIND_BY_EXT",
    "ziso/server/tools/lib/skill_library.py:_INDEX",
    "ziso/server/tools/lib/surface_expand.py:_DERIVATIONS",
    "ziso/server/tools/lib/surface_expand.py:_WORDLIST",
    "ziso/server/tools/lib/tester_fleet.py:TESTER_DOCTRINES",
    "ziso/server/tools/lib/tester_fleet.py:_LANE_COVERAGE",
    "ziso/server/tools/lib/tool_contracts/__init__.py:_cache",
    "ziso/server/tools/lib/tool_manifest.py:RUNTIME_PACKAGES",
    "ziso/server/tools/lib/tool_manifest.py:_MANIFEST_CACHE",
    "ziso/server/tools/lib/tool_manifest.py:_OVERRIDES",
    "ziso/server/tools/lib/tool_manifest.py:_PLATFORM_KEYS",
    "ziso/server/tools/lib/tool_manifest.py:_PY_MODULES",
    "ziso/server/tools/lib/url_hygiene.py:_ID_PARAM_NAMES",
    "ziso/server/tools/lib/ux_tools.py:_action_cache",
    "ziso/server/tools/lib/web_session.py:_LAST",
    "ziso/server/tools/lib/web_session.py:_UI_FIELDS",
}


class TestNoNewModuleGlobals:
    def test_no_new_module_level_mutables(self):
        current = _current()
        new = current - BASELINE
        assert not new, (
            "NEW module-level mutable globals (hidden state machines — the "
            "structural disease behind the ask-loop bug class). Move the state "
            "into the graph state store (registered key) or make it a frozen "
            "constant (tuple):\n  " + "\n  ".join(sorted(new))
        )

    def test_baseline_entries_still_exist(self):
        """Deleted entries leave stale baseline rows — prune them so the
        baseline only ever shrinks."""
        current = _current()
        stale = BASELINE - current
        assert not stale, f"stale baseline rows (prune them): {sorted(stale)[:5]}…"
