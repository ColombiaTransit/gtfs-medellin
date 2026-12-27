# Medellín follow-up — 2026-12-27

## Metro line status: observations across opening hours

Three bounded anonymous GET requests to the official passenger website endpoint, discovered in the page itself: https://www.metrodemedellin.gov.co/_hcms/api/semaforos. All HTTP 200; no scheduled polling.

| Observation UTC | Colombia local | Normal status (2) | Out of service (53) |
|---|---|---:|---:|
| 09:43:02 | 04:43:02 | 6 | 6 |
| 10:56:54 | 05:56:54 | 6 | 6 |
| 20:39:34 | 15:39:34 | 12 | 0 |

All six cable lines H, J, K, L, M, P transitioned from 53 to 2 between the second and third checks. A, B, T, O, 1, 2 remained 2. At 05:56 only those latter six had a static scheduled span containing the observation; at 15:39 all twelve did. Official Sunday opening hours support the planned closure interpretation: https://www.metrodemedellin.gov.co/usuarios.

Afternoon response: 885 bytes, SHA256 a8ceb1af396cb211951d3396cf54695f421ce713fdc94be202e0591f523c65bf. HTTP Date and no-cache/no-store headers present; no Age or Last-Modified. Same JSON schema, same eight status definitions, no new entity or time fields. The response was different from both morning samples. Confirms observed state transition, not telemetry freshness, incident timing, or whether every vehicle is operational. No new arrivals, GPS, or station-level incident data. No actual disruption observed during service; publication permission and incident semantics still outstanding.

## Muuf official website follow-up

Public product pages accessed on 2026-12-27 (HTTP 200):
- https://muuf.app/ and https://muuf.app/app — passenger features and no registration required for ordinary use. Live location is limited to contributing GPS-equipped bus routes.
- https://muuf.app/ciudades — provider states it maintains versioned GTFS with a web editor, MobilityData validation, frequency-based services, geospatial data and an arrival estimation engine linked to Sonar hardware. Published version does not change according to the provider. Standard GTFS format does not imply an openly licensed downloadable dataset. No public GTFS download or passenger API documentation linked on these pages.
- https://muuf.app/terminos — the posted version 1.0 contains placeholders for effective date and other legal details. Section 6 states restrictions on automated API/data access and commercial reuse without written authorization. Conservatively stop automated Muuf API inspection and request explicit permission. No conclusion that draft terms are legally final.
- https://muuf.app/contacto — contact details currently placeholders. Official Google Play listing publishes soporte@sonartelematics.com: https://play.google.com/store/apps/details?hl=es_CO&id=com.sonar.muuf. Commercial contact is also listed at https://sonargps.co/policies/contact-information. No message sent.

This corroborates the APK's GTFS/frequency and vehicle/ETA model evidence but does not validate any actual live or static Muuf payload.

## Colectivos GTFS crosswalk readiness (offline)

Verified the same published 9 December static release digest as the APK audit. Forty-seven routes have 42 distinct short names. Five duplicate labels (001, 002, 005, 006, 007) correspond to different MDO and SAO6 routes. Adding our agency_id resolves all duplicate short-name pairs in this specific feed, not necessarily throughout the region. All 267 trips have entries in frequencies.txt (1,208 rows). Source agency/route/pattern/stop IDs and version mapping are needed; a frequency template alone is not a unique observed trip. Details in evidence JSON. No Muuf routes matched.

Possible independent public-data leads:
- Envigado municipal plan 2024–2027, p.436: https://efpc.envigado.gov.co/wp-content/uploads/2025/04/PDM-ENVIGADO-2024-2027.pdf (22 locally operated TPC routes and separate metropolitan/intermunicipal services at plan date; not proof of present Muuf coverage).
- Rionegro Somos Movilidad service windows and fares: https://somosmovilidad.gov.co/horarios-y-tarifas-del-sistema-de-transporte-de-rionegro/; management report https://somosmovilidad.gov.co/wp-content/uploads/2025/04/Informe_Gestion_Junta_Directiva.pdf (historic SITIRIO data: 30 routes, 240 vehicles, not current Muuf coverage).
- Rionegro official mobility contact: https://movilidad.rionegro.gov.co/web/contactenos/. Request current rules and approved data access, not internal fleet systems.

## Next steps

Request from Sonar: current regional coverage, downloadable GTFS and version, documented authorized passenger realtime API or GTFS-RT, rate limits, source timestamps, stable route/pattern/vehicle/stop IDs, frequency trip descriptors, prediction methodology, coverage gaps and written reuse terms. Request from Metro: arrival data interface, source update cadence, status meaning, incident validity, route and station IDs and written publication terms. No correspondence sent; no production feeds or automated requests added.
