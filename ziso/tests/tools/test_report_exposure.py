"""Exposure-aware reporting, verified with synthetic findings only."""

import copy
import json

import pytest

from ziso.modules.console.lib import cli
from ziso.modules.console.lib import report as console_report
from ziso.server.tools.lib import report_exporter, report_templates
from ziso.server.tools.lib.report_exposure import PRIORITY_POLICY, finding_key, load_metadata, report_finding


def _meta(exposure, source="operator", key="F-1"):
    return {"findings": {key: {"exposure": exposure, "source": source}}}


@pytest.mark.parametrize(
    ("severity", "exposure", "priority"),
    [
        ("critical", "public", "P1"),
        ("high", "public", "P1"),
        ("medium", "public", "P2"),
        ("low", "public", "P3"),
        ("high", "internal", "P2"),
        ("high", "restricted", "P2"),
        ("high", "unknown", "P2"),
        ("bogus", "public", "review"),
        (None, "public", "review"),
    ],
)
def test_priority_policy(severity, exposure, priority):
    finding = {"id": "F-1", "severity": severity}
    out = report_finding(finding, _meta(exposure))
    assert (out["severity"], out["exposure"], out["remediation_priority"]) == (severity, exposure, priority)


@pytest.mark.parametrize(
    "meta",
    [
        None,
        {},
        [],
        _meta("internet"),
        _meta(None),
        _meta(["public"]),
        _meta("public", source="agent"),
        {"findings": {"F-1": {"exposure": "public"}}},
        {"findings": {"F-1": "public"}},
        {"findings": ["F-1"]},
    ],
)
def test_missing_or_unsupported_is_unknown(meta):
    out = report_finding({"id": "F-1", "severity": "high"}, meta)
    assert (out["exposure"], out["exposure_source"], out["remediation_priority"]) == ("unknown", "unknown", "P2")


def test_agent_labels_and_prose_are_never_trusted():
    finding = {
        "id": "F-1",
        "severity": "medium",
        "exposure": "public",
        "exposure_source": "operator",
        "remediation_priority": "P1",
        "endpoint": "https://public.example.test",
    }
    before = copy.deepcopy(finding)
    out = report_finding(finding)
    assert (out["exposure"], out["remediation_priority"]) == ("unknown", "P3")
    assert finding == before


def test_asset_metadata_and_finding_override():
    finding = {"id": "F-1", "asset_id": "A-1", "severity": "high"}
    meta = {"assets": {"A-1": {"exposure": "public", "source": "asset_metadata"}}}
    out = report_finding(finding, meta)
    assert (out["exposure"], out["exposure_source"]) == ("public", "asset_metadata")
    assert report_finding(finding, {**meta, **_meta("restricted")})["exposure"] == "restricted"
    # an invalid explicit override is unknown; it does not fall back to the asset
    assert report_finding(finding, {**meta, **_meta("nope")})["exposure"] == "unknown"


def test_load_metadata_rejects_malformed(tmp_path):
    path = tmp_path / "m.json"
    for bad in ("[]", "{", '{"findings": []}'):
        path.write_text(bad)
        with pytest.raises(ValueError):
            load_metadata(path)


def _engagement(tmp_path):
    eng = tmp_path / "20260101_000000_synthetic.test"
    trails = eng / "audit_trails"
    trails.mkdir(parents=True)
    legacy = {"type": "xss", "endpoint": "/demo", "severity": "high", "description": "synthetic"}
    (trails / "trail.json").write_text(json.dumps({"findings": [legacy]}))
    return eng, legacy


def test_console_report_legacy_finding(tmp_path):
    eng, legacy = _engagement(tmp_path)
    text = console_report.generate_report(eng)
    data = json.loads((eng / "report.json").read_text())
    (found,) = data["findings"]
    assert found["severity"] == "high"
    assert (found["exposure"], found["remediation_priority"]) == ("unknown", "P2")
    # the ID shown to the operator is the key the metadata file uses
    assert found["report_id"] == finding_key(legacy)
    assert found["report_id"] in text and PRIORITY_POLICY in text
    assert data["remediation_priority_policy"] == PRIORITY_POLICY


def test_cli_report_round_trip(tmp_path, capsys):
    eng, legacy = _engagement(tmp_path)
    meta = tmp_path / "exposure.json"
    meta.write_text(json.dumps(_meta("public", key=finding_key(legacy))))
    with pytest.raises(SystemExit) as exc:
        cli.main(["report", str(eng), "--exposure-metadata", str(meta)])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "**Exposure:** public (operator)" in out
    assert "**Remediation priority:** P1" in out
    assert "(HIGH)" in (eng / "report.md").read_text()
    (found,) = json.loads((eng / "report.json").read_text())["findings"]
    assert (found["severity"], found["exposure"], found["remediation_priority"]) == ("high", "public", "P1")


def test_cli_report_errors(tmp_path):
    eng, _ = _engagement(tmp_path)
    bad = tmp_path / "bad.json"
    bad.write_text("{")
    for argv in (["report", str(tmp_path / "none")], ["report", str(eng), "--exposure-metadata", str(bad)]):
        with pytest.raises(SystemExit) as exc:
            cli.main(argv)
        assert exc.value.code == 1
    assert not (eng / "report.md").exists()


def test_final_report_markdown_and_json(tmp_path, monkeypatch):
    monkeypatch.setattr(report_exporter, "REPORTS_DIR", tmp_path, raising=False)
    finding = {"id": "F-1", "type": "xss", "severity": "medium", "endpoint": "/demo", "description": "synthetic"}
    path = report_exporter.generate_report(
        "synthetic", [], [finding], {}, [], final=True, exposure_metadata=_meta("public")
    )
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    assert path.endswith("final_report.md")
    assert PRIORITY_POLICY in text
    assert "| F-1 | xss | MEDIUM | public | operator | P2 |" in text
    data = json.loads((tmp_path / "synthetic" / "data.json").read_text())
    assert data["findings"][0]["remediation_priority"] == "P2"
    assert data["findings"][0]["severity"] == "medium"


@pytest.mark.parametrize("template", ["exec", "technical", "compliance"])
def test_templates_show_exposure(template):
    text = report_templates.render(
        [{"id": "F-1", "type": "xss", "severity": "high"}], template=template, exposure_metadata=_meta("public")
    )
    assert PRIORITY_POLICY in text and "public" in text.replace(PRIORITY_POLICY, "") and "P1" in text.replace(PRIORITY_POLICY, "")
