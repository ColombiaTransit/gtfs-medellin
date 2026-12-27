"""Offline crosswalk audit for the public Metro line-status response; no feed output."""
import argparse
import csv
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from zipfile import ZipFile

EXPLICIT_ALIASES = {"T": "T-A"}  # website label vs static feed label
LOCAL = ZoneInfo("America/Bogota")


def seconds(value):
    h, m, s = map(int, value.split(":"))
    return h * 3600 + m * 60 + s


def audit(payload, gtfs_path, observed_at):
    if observed_at.tzinfo is None:
        raise ValueError("observation time must have timezone")
    if payload.get("ok") is not True:
        raise ValueError("API did not report success")
    data = payload["data"]
    states = {}
    for item in data["estados"]:
        if item["id"] in states:
            raise ValueError("duplicate status id")
        states[item["id"]] = item
    local = observed_at.astimezone(LOCAL)
    date = local.strftime("%Y%m%d")
    weekday = local.strftime("%A").lower()
    now = local.hour * 3600 + local.minute * 60 + local.second
    with ZipFile(gtfs_path) as z:
        def rows(name):
            with io.TextIOWrapper(z.open(name), encoding="utf-8-sig") as file:
                yield from csv.DictReader(file)
        routes = list(rows("routes.txt"))
        active = {r["service_id"] for r in rows("calendar.txt")
                  if r["start_date"] <= date <= r["end_date"] and r[weekday] == "1"}
        for r in rows("calendar_dates.txt"):
            if r["date"] == date:
                if r["exception_type"] == "1":
                    active.add(r["service_id"])
                elif r["exception_type"] == "2":
                    active.discard(r["service_id"])
        trips = list(rows("trips.txt"))
        active_trips = {r["trip_id"]: r["route_id"] for r in trips if r["service_id"] in active}
        bounds = {}
        for r in rows("stop_times.txt"):
            route = active_trips.get(r["trip_id"])
            if route is None or not r["departure_time"] or not r["arrival_time"]:
                continue
            start, end = seconds(r["departure_time"]), seconds(r["arrival_time"])
            lo, hi = bounds.get(route, (start, end))
            bounds[route] = min(lo, start), max(hi, end)
        stop_count = sum(1 for _ in rows("stops.txt"))
    result = []
    seen = set()
    for item in data["semaforos"]:
        line = item["lineaId"]
        if line in seen:
            raise ValueError("duplicate source line")
        seen.add(line)
        label = EXPLICIT_ALIASES.get(line, line)
        matches = [r for r in routes if r["route_short_name"] == label]
        state = states.get(item["estado"])
        route_id = matches[0]["route_id"] if len(matches) == 1 else None
        window = bounds.get(route_id)
        inside = window[0] <= now <= window[1] if window else None
        # A red/amber signal alone never establishes an incident or its time.
        if route_id is None or state is None:
            decision = "unresolved"
        elif state["color"].lower() in {"rojo", "amarillo"}:
            decision = "review_during_static_window" if inside else "outside_or_unknown_window"
        elif item["estado"] == "2":
            decision = "normal_status_only"
        else:
            decision = "manual_status_review"
        result.append(dict(line=line, status_id=item["estado"], route_id=route_id,
                           match_count=len(matches), static_window_seconds=window,
                           inside_static_window=inside, decision=decision))
    return dict(observed_at=observed_at.isoformat(), local_time=local.isoformat(),
                sha256=hashlib.sha256(Path(gtfs_path).read_bytes()).hexdigest(),
                route_count=len(routes), stop_count=stop_count, trip_count=len(trips),
                active_service_ids=sorted(active), active_trip_count=len(active_trips),
                matched=sum(r["route_id"] is not None for r in result), lines=result,
                limits="same-day static span only; no incident, freshness, trip or GPS proof; no GTFS-RT emitted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status-json", type=Path, required=True)
    parser.add_argument("--gtfs", type=Path, required=True)
    parser.add_argument("--observed-at", type=datetime.fromisoformat, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.status_json.read_text()), args.gtfs, args.observed_at),
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
