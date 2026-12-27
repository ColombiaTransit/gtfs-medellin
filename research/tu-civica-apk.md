# Tu Cívica 1.0.22 — APK follow-up (2026-12-27)

Source: user-provided `Tu+Civica_1.0.22_APKPure.xapk` (third-party archive packaging; original vendor signature/source not independently verified). XAPK SHA256 `b7805a9ce58f6238a0dd39a7b97af2bc5fb62186a6391c656dfe8c270799d95a`; package `com.co.civica.tucivica`, version 1.0.22, version code 22. Base APK and three configuration splits (en, xxhdpi, arm64_v8a). Base SHA256 `e34495fa60986c1b88860b8082a4ee8cd0e40e9ff44a36089ee21be7803e9a11`. Static ZIP/DEX/resource analysis only; application not executed, no APK or disassembled code committed.

## Passenger-information findings

| Evidence | Interpretation |
|---|---|
| `https://api-metro-lines-info.civica.com.co/` (classes.dex) | Dedicated line-info API base string; DEX inspection located this literal in a static initializer. |
| `semaforos`, `estados`, `lineaId` | Exact DEX strings also seen as keys in the already verified operator website status JSON; possible relationship, not proven equivalence. |
| `stations`, `supportsTrainProximity` | Exact DEX strings indicating station and train proximity concepts; not a verified wire schema. |
| `[Pantalla] selectedStationId=`, ` -> lineas disponibles=` | DEX strings consistent with station/line selection. |
| `ic__tiemposdellegada`, `Estado de las líneas` | Resource names/text consistent with arrival times and line status UI. |

Do not confuse generic `proximityOn` with train proximity: code references in the APK tie it to crash/device diagnostic fields (battery/orientation/etc.). No evidence that this is a transit field.

No verified arrival API relative path, HTTP contract, arrival units or train identifier established from the readable transit strings. Symbols are obfuscated; no attempt to decrypt protected application data or bypass access controls. No account, payment or card API used or documented.

## Limited live check

One anonymous GET to the literal base URL above, 2026-12-27 09:51:09 UTC (04:51:09 America/Bogota). HTTP 403, application/json, message `Missing Authentication Token`, code `BAD_REQUEST`. This may be a gateway's generic response to an unmapped root as well as an authentication requirement. It does **not** show that all paths require authentication, nor that any path is public. Stopped at this response: no path guessing, credential extraction, replay or auth bypass.

The official website endpoint `https://www.metrodemedellin.gov.co/_hcms/api/semaforos` remains the only verified public realtime passenger data endpoint from this investigation. Its 12/12 route mapping is unchanged. No actual arrival estimates, vehicle coordinates, named trips or stop identifiers collected. No GTFS-RT feed published.

## Next steps

- Contact Metro de Medellín for the documented passenger-data interface, authentication policy where applicable, usage limits and reuse permission. Request a sample of station arrival predictions with timestamps and direction identifiers.
- If legitimately available, inspect passenger-only network traffic via normal app usage with user consent and without capturing credentials, account details or payments. Stop if unavailable or access restricted.
- Crosswalk actual station and line IDs against the published static feed, assess whether trip identity or frequency-trip descriptors can be supported, and compare predictions to observed arrivals.
- Muuf remains a separate bus/GPS candidate; subsequently supplied and examined in [Muuf APK audit](muuf-apk.md).

## Reproduce static evidence

```sh
python3 research/tools/audit_tu_civica_xapk.py /path/to/Tu+Civica_1.0.22_APKPure.xapk
```

The script returns only a fixed allowlist of public transit-related strings, hashes and source manifest metadata. It does not execute or modify the XAPK, make network calls or extract any secret.
