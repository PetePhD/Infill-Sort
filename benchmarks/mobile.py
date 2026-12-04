"""Replay public iNaturalist timestamps. Run this file to populate a local cache."""

import argparse
import gzip
import json
import subprocess
import time
from datetime import datetime
from itertools import groupby
from pathlib import Path
from urllib.parse import urlencode


ANCHORS = (200_000_000, 250_000_000, 300_000_000)


def rows(cache, name, download, **filters):
    path = cache / (name + ".json.gz")
    if path.exists():
        with gzip.open(path, "rt") as stream:
            return json.load(stream)
    if not download:
        raise FileNotFoundError(f"Missing {path.name}. Populate the mobile cache with mobile.py.")
    params = dict(per_page=200, order="asc", order_by="id",
                  fields="id,created_at,time_observed_at,user.id,oauth_application_id", **filters)
    url = "https://api.inaturalist.org/v2/observations?" + urlencode(params)
    data = subprocess.check_output(["curl", "--fail", "--silent", "--show-error", "--compressed",
                                    "--retry", "3", "--max-time", "120", url])
    records = [[r["id"], r["user"]["id"], r.get("oauth_application_id"),
                r.get("created_at"), r.get("time_observed_at")] for r in json.loads(data)["results"]]
    tmp = path.with_suffix(".part")
    with gzip.open(tmp, "wt") as stream:
        json.dump(records, stream)
    tmp.replace(path)
    time.sleep(1.1)
    return records


def observer_periods(cache, download):
    for anchor in ANCHORS:
        target = 64 if anchor == ANCHORS[-1] else 32
        users = {}
        cursor = anchor
        for page in range(4 if target == 64 else 1):
            name = f"seed-{anchor}" if page == 0 else f"seed-{anchor}-{page}"
            seeds = rows(cache, name, download, id_above=cursor)
            for _, user, app, _, _ in seeds:
                if app in (2, 3):
                    users.setdefault(user, app)
                if len(users) == target:
                    break
            if len(users) == target or len(seeds) < 200:
                break
            cursor = seeds[-1][0]
        for i, (user, app) in enumerate(users.items()):
            records = rows(cache, f"mobile-{anchor}-{i:02}", download, id_above=anchor,
                           id_below=anchor + 25_000_000, user_id=user, oauth_application_id=app)
            if any((who, client) != (user, app) for _, who, client, _, _ in records):
                raise ValueError("Observer or client changed in the cached cohort")
            yield records


def cases(cache):
    for records in observer_periods(cache, False):
        events = []
        for oid, _, _, created, observed in records:
            if created and observed:
                times = [datetime.fromisoformat(s.replace("Z", "+00:00")) for s in (created, observed)]
                if any(t.utcoffset() is None for t in times):
                    raise ValueError("A source timestamp lacks a time zone")
                events.append((int(times[0].timestamp()), oid, int(times[1].timestamp())))
        events.sort()  # Upload second, then observation ID to break upload-time ties.
        if len(events) < 128:
            continue
        original = [r[2] for r in events[:128]]
        yield "mobile_history", -1, original
        history = sorted(original)
        first_hour, last_hour = events[127][0] // 3600, events[-1][0] // 3600
        for hour, items in groupby(events[128:], key=lambda r: r[0] // 3600):
            incoming = [r[2] for r in items]
            combined = history + incoming
            if first_hour < hour < last_hour:
                yield "mobile_hour", len(history), combined
            history = sorted(combined)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cache", type=Path)
    cache = ap.parse_args().cache
    cache.mkdir(parents=True, exist_ok=True)
    print("Cached", sum(1 for _ in observer_periods(cache, True)), "observer-period queries")
