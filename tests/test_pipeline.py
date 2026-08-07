import json
from pathlib import Path

from globaldays.pipeline import run


def test_builds_accessible_idempotent_campaign_packages(tmp_path: Path) -> None:
    first = run(Path("data/sample"), tmp_path)
    first_feed = (tmp_path / "campaign-feed.json").read_text(encoding="utf-8")
    second = run(Path("data/sample"), tmp_path)
    assert first == second
    assert first_feed == (tmp_path / "campaign-feed.json").read_text(encoding="utf-8")
    feed = json.loads(first_feed)
    assert first["campaigns"] == 3
    assert all(item["alt_text"] for item in feed)
    assert all(item["approval"]["required"] for item in feed)
    assert all(item["auto_publish"] is False for item in feed)
    assert all((tmp_path / item["assets"]["instagram_square"]).exists() for item in feed)


def test_converts_local_publication_time_to_utc(tmp_path: Path) -> None:
    run(Path("data/sample"), tmp_path)
    feed = json.loads((tmp_path / "campaign-feed.json").read_text(encoding="utf-8"))
    peru = next(item for item in feed if item["country_code"] == "PE")
    assert peru["publish_at_utc"].endswith("+00:00")
    assert "14:00:00" in peru["publish_at_utc"]
