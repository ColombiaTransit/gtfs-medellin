"""Offline inspection of selected transit-related strings, not APK execution."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path
from zipfile import ZipFile

TARGETS = (
    "https://api-metro-lines-info.civica.com.co/",
    "semaforos", "estados", "lineaId", "stations", "supportsTrainProximity",
    "[Pantalla] selectedStationId=", " -> lineas disponibles=",
)
RESOURCE_TARGETS = ("ic__tiemposdellegada", "Estado de las líneas")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def dex_strings(data):
    if not data.startswith(b"dex\n"):
        raise ValueError("not a DEX file")
    count, offset = struct.unpack_from("<II", data, 56)
    for index in range(count):
        pos = struct.unpack_from("<I", data, offset + 4 * index)[0]
        while data[pos] & 128:
            pos += 1
        pos += 1
        yield data[pos:data.index(0, pos)].decode("utf-8", "replace")


def audit(path):
    raw = Path(path).read_bytes()
    with ZipFile(io.BytesIO(raw)) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        apk_name = manifest["package_name"] + ".apk"
        base = archive.read(apk_name)
        with ZipFile(io.BytesIO(base)) as apk:
            found = {}
            for name in apk.namelist():
                if name.startswith("classes") and name.endswith(".dex"):
                    content = set(dex_strings(apk.read(name)))
                    found[name] = [target for target in TARGETS if target in content]
            resources = apk.read("resources.arsc")
    return {
        "xapk_sha256": digest(raw),
        "package": manifest["package_name"],
        "version": manifest["version_name"],
        "version_code": manifest["version_code"],
        "base_apk_sha256": digest(base),
        "split_configs": manifest["split_configs"],
        "dex_exact_string_hits": found,
        "resource_string_hits": [
            s for s in RESOURCE_TARGETS
            if s.encode("utf-8") in resources or s.encode("utf-16le") in resources
        ],
        "limitations": "String presence only; no route, schema, authentication or live data verified. No APK executed.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xapk", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.xapk), ensure_ascii=False, indent=2))
