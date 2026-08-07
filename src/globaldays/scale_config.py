from __future__ import annotations

import hashlib
import math
import random
from datetime import UTC, date, datetime, timedelta


PROJECT = 'globaldays-multicloud'
BULK_ENDPOINT = '/v1/campaigns/bulk'
REQUIRED_FIELDS = ('record_id', 'country_code', 'holiday', 'date', 'language', 'timezone', 'audience_size')
CATEGORY_FIELD = 'country_code'
NUMERIC_FIELDS = ('audience_size',)


def stable_id(project: str, seed: int, index: int) -> str:
    return hashlib.sha256(f"{project}:{seed}:{index}".encode()).hexdigest()[:24]


def stable_rng(seed: int, index: int) -> random.Random:
    digest = hashlib.sha256(f"{seed}:{index}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))

def generate_record(index: int, seed: int) -> dict[str, object]:
    rng = stable_rng(seed, index)
    countries = [("PE", "es", "America/Lima"), ("BR", "pt", "America/Sao_Paulo"), ("US", "en", "America/New_York"), ("IN", "en", "Asia/Kolkata"), ("JP", "ja", "Asia/Tokyo")]
    country, language, timezone = countries[index % len(countries)]
    day = date(2026, 1, 1) + timedelta(days=index % 365)
    return {"record_id": stable_id(PROJECT, seed, index), "country_code": country, "holiday": f"global-day-{index % 80:02d}", "date": day.isoformat(), "language": language, "timezone": timezone, "audience_size": rng.randint(1_000, 5_000_000)}

