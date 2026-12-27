"""Offline, allowlisted inspection of Muuf's Flutter AOT transit metadata."""
import argparse
import hashlib
import io
import json
import re
from pathlib import Path
from zipfile import ZipFile

GROUPS = {
    "backend": ("https://api.muuf.app/v2", "graphql-transport-ws", "GraphQLWebSocketChannel"),
    "region_and_static_models": (
        "Query$Regiones$regions", "Query$LocalizarRegion$locateRegion",
        "Query$ExisteRegion$region", "Query$VersionRegion$region$version",
        "Query$RutasRegion$region$routes", "Query$RutasRegion$region$routes$agency",
        "Query$RutasRegion$region$routes$patterns",
        "Query$DetalleRuta$region$route$patterns$shape",
        "Query$DetalleRuta$region$route$patterns$stops$location",
        "Query$DetalleRuta$region$route$patterns$services$calendar",
        "Query$DetalleRuta$region$route$patterns$services$frequencies",
        "Query$ParaderosRegion$region$stops$items$location",
        "Query$ParaderosRegion$region$stops$items$routes",
    ),
    "live_models": (
        "Subscription$VehiculosRuta", "Subscription$VehiculosRuta$routeVehicles",
        "Subscription$VehiculosRuta$routeVehicles$realtime",
        "Subscription$VehiculosRuta$routeVehicles$vehicles",
        "Subscription$VehiculosRuta$routeVehicles$vehicles$position",
        "Subscription$VehiculosRuta$routeVehicles$vehicles$progress",
        "Subscription$VehiculosRuta$routeVehicles$vehicles$progress$lastStop",
        "Subscription$VehiculosRuta$routeVehicles$vehicles$progress$nextStop",
        "Query$PlanViaje$region$tripPlan$itineraries$legs$vehicle",
    ),
    "standalone_candidate_fields": (
        "regionCode", "routeId", "patternId", "vehicleId", "latitude", "longitude",
        "bearing", "speed", "heading", "timestamp", "sourceTimeStamp",
        "realtimeEnabled", "etaSeconds", "headwaySeconds", "stopSequence",
        "lastStop", "nextStop", "arrival", "direction", "coordinates", "stations",
    ),
    "eta_ui_symbols": ("BaseEta", "EtaBus", "etasDelParadero", "textoEta"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect_binary(data):
    # Equivalent to ASCII strings -a -n 5. Exact matches only; no secrets or raw dump.
    strings = {m.group().decode("ascii") for m in re.finditer(rb"[ -~]{5,}", data)}
    return {group: [value for value in values if value in strings]
            for group, values in GROUPS.items()}


def audit(path):
    raw = Path(path).read_bytes()
    with ZipFile(io.BytesIO(raw)) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        base = archive.read(manifest["package_name"] + ".apk")
        split = archive.read("config.arm64_v8a.apk")
        with ZipFile(io.BytesIO(split)) as apk:
            lib = apk.read("lib/arm64-v8a/libapp.so")
        with ZipFile(io.BytesIO(base)) as apk:
            flutter = any(n.startswith("assets/flutter_assets/") for n in apk.namelist())
    return {
        "xapk_sha256": digest(raw),
        "package": manifest["package_name"],
        "version": manifest["version_name"],
        "version_code": manifest["version_code"],
        "base_sha256": digest(base),
        "arm64_split_sha256": digest(split),
        "libapp_sha256": digest(lib),
        "flutter_assets_present": flutter,
        "hits": inspect_binary(lib),
        "limits": "Exact string presence only. Model names are not a verified wire schema. Standalone fields may have unrelated meanings.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xapk", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.xapk), indent=2, ensure_ascii=False))
