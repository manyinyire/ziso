"""Fresh-install and configuration regressions found during the Ziso rename."""

import json


def test_cold_tool_catalog_does_not_reenter_itself(monkeypatch):
    from ziso.server.tools.lib import dispatch

    original = dispatch.get_tool_catalog
    calls = []

    def once():
        calls.append(True)
        assert len(calls) == 1, "catalog rendering recursively called itself"
        return original()

    monkeypatch.setattr(dispatch, "_TOOL_DESC_CACHE", None)
    monkeypatch.setattr(dispatch, "get_tool_catalog", once)
    assert dispatch._TOOL_DESCRIPTIONS()
    assert len(calls) == 1


def test_provider_override_preserves_other_providers(tmp_path, monkeypatch):
    from ziso.server.providers import lib as providers

    config = tmp_path / "providers.json"
    first = {"base_url": "https://first.example/v1"}
    second = {"base_url": "https://second.example/v1"}
    config.write_text(json.dumps({"first": first}))
    monkeypatch.setattr(providers, "providers_json_path", lambda: config)
    providers.save_provider_override("second", second)
    assert json.loads(config.read_text()) == {"first": first, "second": second}


def test_recording_uses_named_swarm_folder(tmp_path, monkeypatch):
    from ziso.server.swarm import registry
    from ziso.server.web.console_api import _recording_dir

    folder = tmp_path / "named-swarm"
    monkeypatch.setattr(registry, "find_folder", lambda session: folder)
    assert _recording_dir("swarm-example") == folder / "recording"


def test_identity_headers_are_loaded_from_configuration(monkeypatch):
    from ziso.server.tools.lib import transport_guards as guards

    monkeypatch.setattr(guards, "_config", lambda: {
        "guardrail_rate_per_sec": 0,
        "guardrails": {"identity_headers": {"test.example": {"X-Researcher": "test-operator"}}},
    })
    monkeypatch.setattr(guards, "_PENDING_IDENTITY", {})
    assert guards.guard("https://test.example/path") is None
    assert guards._PENDING_IDENTITY == {"X-Researcher": "test-operator"}
