"""Exercise local/hosted orchestration without contacting the remote service."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import TYPE_CHECKING, Self

import pytest

from bmrb_extract_evaluation import corpus_compare_run as runner

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.medium


def test_hosted_resume_reuses_completed_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A completed, matching observation must not create another session."""
    source = tmp_path / "case.nef"
    source.write_text("data_fixture\n", encoding="utf-8")
    case = SimpleNamespace(path="case.nef", pathway="bmrbdep", category="chemical_shifts", file_type="nm-uni-nef")
    monkeypatch.setattr(runner, "fixture_path", lambda path: tmp_path / path)
    monkeypatch.setattr(runner, "cases", lambda: [case])
    digest = runner.hashlib.sha256(source.read_bytes()).hexdigest()
    (tmp_path / "hosted.json").write_text(
        json.dumps({"cases": [{"path": case.path, "sha256": digest, "status": "accepted"}]}),
        encoding="utf-8",
    )

    class NoNetwork:
        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_: object) -> None:
            return None

        def request(self, *_: object, **__: object) -> None:
            pytest.fail("Completed hosted observation unexpectedly triggered a network call")

    monkeypatch.setattr(runner.httpx, "Client", lambda **_: NoNetwork())
    runner.run_hosted(tmp_path, limit=None, delay=0, timeout=5)


def test_hosted_unsupported_is_checkpointed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Unsupported hosted pathway is recorded explicitly, without a session."""
    source = tmp_path / "case.peaks"
    source.write_text("example\n", encoding="utf-8")
    case = SimpleNamespace(path="case.peaks", pathway="onedep_separated", category="peaks", file_type="nm-pea-any")
    monkeypatch.setattr(runner, "fixture_path", lambda path: tmp_path / path)
    monkeypatch.setattr(runner, "cases", lambda: [case])

    class NoNetwork:
        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_: object) -> None:
            return None

        def request(self, *_: object, **__: object) -> None:
            pytest.fail("Unsupported format unexpectedly triggered a network call")

    monkeypatch.setattr(runner.httpx, "Client", lambda **_: NoNetwork())
    runner.run_hosted(tmp_path, limit=None, delay=0, timeout=5)
    rows = json.loads((tmp_path / "hosted.json").read_text(encoding="utf-8"))["cases"]
    assert rows[0]["status"] == "unsupported"


def test_backfill_uses_existing_session_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Backfill checks conversion identity and never submits a conversion."""
    existing = {"cases": [{"path": "a.str", "sha256": "abc", "conversion_id": 17, "status": "accepted"}]}
    (tmp_path / "dev.json").write_text(json.dumps(existing), encoding="utf-8")
    requests = []

    class Client:
        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_: object) -> None:
            return None

    monkeypatch.setattr(runner.httpx, "Client", lambda **_: Client())

    def fake_api(_client: object, method: str, endpoint: str, **kwargs: object) -> dict:
        requests.append((method, endpoint))
        assert method == "GET"
        assert endpoint == "session"
        return {"conversion_id": 17, "consented": True}

    monkeypatch.setattr(runner, "api", fake_api)
    from bmrb_extract_evaluation import corpus_hosted

    def fake_download(_client: object, token: str, _folder: Path) -> dict:
        assert token == "private-session-token"
        return {"status": "downloaded", "files": [{"path": "result.str", "sha256": "0123"}]}

    monkeypatch.setattr(corpus_hosted, "download_artifacts", fake_download)
    result = runner.backfill_hosted(tmp_path, runner="dev", tokens={"a.str": "private-session-token"})
    assert result["downloaded"] == 1
    assert requests == [("GET", "session")]
    result_file = (tmp_path / "dev.json").read_text(encoding="utf-8")
    assert "private-session-token" not in result_file
    assert "result.str" in result_file


def test_backfill_rejects_wrong_conversion_id(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Never fetch artifacts from a token belonging to another conversion."""
    (tmp_path / "hosted.json").write_text(
        json.dumps({"cases": [{"path": "a.str", "sha256": "abc", "conversion_id": 17}]}), encoding="utf-8"
    )

    class Client:
        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_: object) -> None:
            return None

    monkeypatch.setattr(runner.httpx, "Client", lambda **_: Client())
    monkeypatch.setattr(runner, "api", lambda *_args, **_kwargs: {"conversion_id": 18, "consented": True})
    result = runner.backfill_hosted(tmp_path, runner="hosted", tokens={"a.str": "secret"})
    assert result["unavailable"] == 1
    row = json.loads((tmp_path / "hosted.json").read_text(encoding="utf-8"))["cases"][0]
    assert row["artifacts"]["reason"] == "ConversionIdMismatch"
    assert "secret" not in json.dumps(row)


def test_backfill_only_path_does_not_touch_other_records(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A single-fixture backfill cannot use its token for another fixture."""
    records = {
        "cases": [
            {"path": "one.str", "sha256": "a", "conversion_id": 10},
            {"path": "two.str", "sha256": "b", "conversion_id": 11},
        ]
    }
    (tmp_path / "hosted.json").write_text(json.dumps(records), encoding="utf-8")
    calls = []

    class Client:
        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_: object) -> None:
            return None

    monkeypatch.setattr(runner.httpx, "Client", lambda **_: Client())

    def fake_api(_client: object, method: str, endpoint: str, **kwargs: object) -> dict:
        calls.append((method, endpoint))
        return {"conversion_id": 10, "consented": True}

    monkeypatch.setattr(runner, "api", fake_api)
    from bmrb_extract_evaluation import corpus_hosted

    monkeypatch.setattr(corpus_hosted, "download_artifacts", lambda *_args: {"status": "downloaded", "files": []})
    result = runner.backfill_hosted(tmp_path, runner="hosted", tokens={"one.str": "private-token"}, only_path="one.str")
    assert result == {"downloaded": 1, "unavailable": 0, "skipped": 0}
    assert calls == [("GET", "session")]
    updated = json.loads((tmp_path / "hosted.json").read_text(encoding="utf-8"))["cases"]
    assert "artifacts" in updated[0]
    assert "artifacts" not in updated[1]


def test_private_session_checkpoint_is_restricted_and_not_in_results(tmp_path: Path) -> None:
    """Session tokens are stored independently from shareable observations."""
    import os

    runner.retain_private_session(tmp_path, "hosted", "a.str", "production-secret")
    runner.retain_private_session(tmp_path, "dev", "a.str", "dev-secret")
    token_file = tmp_path / "session-tokens.json"
    assert runner.read_private_tokens(token_file) == {
        "hosted": {"a.str": "production-secret"},
        "dev": {"a.str": "dev-secret"},
    }
    if os.name == "posix":
        assert token_file.stat().st_mode & 0o077 == 0
    assert not (tmp_path / "hosted.json").exists()
    assert not (tmp_path / "dev.json").exists()
