# Muuf 2.0.1 — passenger-data APK audit (2026-12-27)

User-provided Muuf_+Real-time+Transit_2.0.1_APKPure.xapk. Package com.sonar.muuf, version 2.0.1, version code 210007, Android Flutter AOT, base and four configuration APKs (arm64-v8a, de, en, xxhdpi). Archive provenance is third-party packaging; original vendor signature/source not independently verified. SHA256 and exact string evidence in [evidence JSON](evidence/2026-12-27-muuf-apk.json).

## Passenger data capabilities

[Google Play](https://play.google.com/store/apps/details?id=com.sonar.muuf) describes bus locations for Medellín and Rionegro; [vendor passenger product](https://www3.sonaravl.com/transit/experiencie) describes live locations and disruptions. A [historical Envigado report](https://www.revistanuevomilenio.com/post/la-aplicaci%C3%B3n-muuf-que-brinda-informaci%C3%B3n-del-transporte-p%C3%BAblico) describes operator participation. These do not prove present-day coverage or access rights. Distinguish Sonar's operator fleet platform from ordinary passenger information; no operator platform was accessed.

The supplied APK contains Flutter assets and arm64 `libapp.so`. Static ASCII extraction confirmed the literal `https://api.muuf.app/v2`, `graphql-transport-ws`, and `GraphQLWebSocketChannel`. Generated model class names indicate these passenger functions:

| Operation/model evidence | Potential use |
|---|---|
| Regiones, LocalizarRegion, ExisteRegion, VersionRegion | Regional discovery and data version |
| RutasRegion: routes, agency, patterns | Route/agency/pattern crosswalk |
| DetalleRuta: patterns, shape, stops/location, services/calendar/frequencies | Static GTFS improvement, route variants and service windows |
| ParaderosRegion: stops/items/location/routes | Stop crosswalk |
| VehiculosRuta subscription: routeVehicles, realtime, vehicles/position, vehicles/progress/lastStop and nextStop | VehiclePositions and potential stop progression |
| PlanViaje: itinerary legs/vehicle | Journey planning, not necessarily live predictions |

Standalone string hits include regionCode, routeId, patternId, vehicleId, latitude, longitude, bearing, speed, heading, timestamp, sourceTimeStamp, realtimeEnabled, etaSeconds, headwaySeconds, stopSequence, lastStop, nextStop, arrival, direction, coordinates. ETA UI/model symbols include BaseEta, EtaBus, etasDelParadero and textoEta. These are **not verified fields of a live response**; some may belong to client-side calculations or generic geolocation libraries. No evidence that ETA is a backend prediction rather than computed locally. Exact strings and nested model names are reproducible through the allowlisted auditor; no app executed, no APK or disassembled code committed.

## Limited anonymous live requests

Source literal base URL above, read-only GET, one request per test, December 27 UTC:

| Time | Test | Result |
|---|---|---|
| 10:50:46 | Base URL, no query | HTTP 400, GET query missing. |
| 10:51:12 | Minimal region query using model name (`query Regiones { regions { __typename } }`) | HTTP 400, GRAPHQL_VALIDATION_FAILED: Cannot query field "regions" on type "Query". |
| 10:51:36 | Standard GraphQL root schema query (field names only) | HTTP 400, GraphQL introspection is not allowed. |

The server is reachable and behaves as GraphQL; the regional schema from the APK is not confirmed on this anonymous base URL. A gateway/namespace/version difference is possible. Introspection restriction respected; stopped. No further route guessing, validation-error enumeration, authentication attempts, websocket subscriptions, credentials, personal information or vehicle record collection. No verified live regional catalog, bus GPS, predictions, service alerts or native GTFS-RT.

## Static crosswalk readiness

Checked our [Colectivos latest release](https://github.com/ColombiaTransit/gtfs-medellin-colectivos/releases/tag/latest) published 2026-12-09 06:39:14 UTC, asset gtfs-medellin-colectivos.zip (ID 916223418). HTTP 200, 1,460,476 bytes, verified SHA256 4c4ae945ce1b20a53ead9964cb09232bffab132ca60f407888a1e1063726763f. 47 bus routes, 1,134 stops, 267 trips; frequencies.txt present. Five route_short_name groups have duplicates. This is the feeder/colectivo feed, not a census of all TPC routes or proof Muuf covers these operators. No real Muuf route IDs were available; actual crosswalk not attempted. The Metro main feed's 12 line-status mappings remain independent.

Use region + agency + route source ID + pattern/direction, with stop order and geometry to resolve duplicates. For frequency trips, match a known service date/start_time and template trip only if verified by actual observation; no speculative trip identifiers. Retain unmatched routes rather than forcing links. Include the Rionegro feed separately if verified regional data is supplied.

## Readiness and next steps

- VehiclePositions: strong model evidence but no actual positions, vehicle identifiers or source timestamp validated.
- TripUpdates: ETA/progress models are candidates; need live stop predictions, route/pattern/stop mapping, verified freshness and trip identity. Do not equate computed ETA with server predictions.
- ServiceAlerts: vendor advertises alerts; no Muuf live alert payload verified. Metro's separate public line-status endpoint remains the only verified passenger status data for this city in this research.
- Static GTFS: promising calendar/frequency/geometry models; no data retrieved.
- Ask Sonar Telematics for documented passenger API and supported region catalog, query/subscription access, limits and redistribution rights, ideally a sanitized sample. With permission, normal passenger app network observation could validate requests and data without credentials or bypass.
- No polling, production publication or feed pipeline changes. Native GTFS-RT not verified.

## Reproduce

```sh
python3 research/tools/audit_muuf_xapk.py /path/to/Muuf_+Real-time+Transit_2.0.1_APKPure.xapk
python3 -m unittest discover -s research/tests -v
```

Follow-up: [official website and terms](realtime-followup.md#muuf-official-website-follow-up) confirm GTFS features and posted access restrictions; do not make automated Muuf API requests without written authorization.
