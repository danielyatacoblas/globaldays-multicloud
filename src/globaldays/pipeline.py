from __future__ import annotations

import hashlib
import html
import json
from datetime import UTC, date, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo


SLOGANS = {
    "es": "Celebremos {holiday}: una historia que nos une",
    "en": "Celebrate {holiday}: a story that brings us together",
    "pt": "Celebre {holiday}: uma história que nos une",
}


def _publication_utc(day: str, timezone: str) -> str:
    local = datetime.combine(date.fromisoformat(day), time(9), tzinfo=ZoneInfo(timezone))
    return local.astimezone(UTC).isoformat()


def _campaign_svg(title: str, country: str, colors: list[str], alt_text: str) -> str:
    first, second = (colors + ["#0f172a", "#38bdf8"])[:2]
    return f"""<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"1080\" height=\"1080\" role=\"img\" aria-label=\"{html.escape(alt_text)}\">
  <rect width=\"1080\" height=\"1080\" fill=\"{first}\"/>
  <path d=\"M0 760 L1080 380 L1080 1080 L0 1080Z\" fill=\"{second}\"/>
  <rect x=\"90\" y=\"115\" width=\"900\" height=\"430\" rx=\"32\" fill=\"#ffffff\" fill-opacity=\"0.94\"/>
  <text x=\"540\" y=\"270\" text-anchor=\"middle\" font-family=\"Arial,sans-serif\" font-size=\"60\" font-weight=\"700\" fill=\"#0f172a\">{html.escape(title)}</text>
  <text x=\"540\" y=\"390\" text-anchor=\"middle\" font-family=\"Arial,sans-serif\" font-size=\"40\" fill=\"#334155\">{html.escape(country)}</text>
  <text x=\"540\" y=\"955\" text-anchor=\"middle\" font-family=\"Arial,sans-serif\" font-size=\"30\" fill=\"#ffffff\">#GlobalDays · revisión humana requerida</text>
</svg>"""


def run(input_dir: Path, output_dir: Path) -> dict[str, object]:
    holidays = json.loads((input_dir / "holidays.json").read_text(encoding="utf-8"))
    if not isinstance(holidays, list) or not holidays:
        raise ValueError("holidays.json must contain at least one holiday")

    feed: list[dict[str, object]] = []
    for holiday in holidays:
        required = {"country_code", "country", "holiday", "date", "language", "timezone", "colors"}
        missing = required - holiday.keys()
        if missing:
            raise ValueError(f"missing holiday fields: {sorted(missing)}")
        identity = "|".join(str(holiday[key]) for key in sorted(required))
        campaign_id = hashlib.sha256(identity.encode()).hexdigest()[:12]
        language = holiday["language"]
        slogan = SLOGANS.get(language, SLOGANS["en"]).format(holiday=holiday["holiday"])
        alt_text = f"Campaña de {holiday['holiday']} para {holiday['country']}, con colores de su bandera."
        campaign_dir = output_dir / "campaigns" / campaign_id
        campaign_dir.mkdir(parents=True, exist_ok=True)
        image = campaign_dir / "instagram-square.svg"
        image.write_text(
            _campaign_svg(holiday["holiday"], holiday["country"], holiday["colors"], alt_text),
            encoding="utf-8",
        )
        manifest = {
            "campaign_id": campaign_id,
            "country_code": holiday["country_code"],
            "holiday": holiday["holiday"],
            "publish_at_utc": _publication_utc(holiday["date"], holiday["timezone"]),
            "publish_timezone": holiday["timezone"],
            "copy": slogan,
            "alt_text": alt_text,
            "hashtags": ["#GlobalDays", f"#{holiday['country_code']}"],
            "assets": {"instagram_square": str(image.relative_to(output_dir)).replace("\\", "/")},
            "generation": {"adapter": "deterministic-local", "external_ai_called": False},
            "approval": {"required": True, "approved_by": None},
            "auto_publish": False,
        }
        (campaign_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        feed.append(manifest)

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "campaign-feed.json").write_text(
        json.dumps(feed, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return {
        "project": "globaldays-multicloud",
        "status": "LOCAL_VERIFIED",
        "campaigns": len(feed),
        "external_ai_called": False,
        "auto_publish": False,
    }
