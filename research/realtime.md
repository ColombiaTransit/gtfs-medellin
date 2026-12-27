# Medellín realtime discovery — 2026-12-27

Scope: Metro rail, Metrocable, tram, Metroplús, and separate urban/feeder bus leads.
Research only; no automated polling, production publication or modification of the static pipeline.

## 1. Rider apps and source register

| Candidate | Package / source | Evidence and limitations |
|---|---|---|
| Tu Cívica | [com.co.civica.tucivica](https://play.google.com/store/apps/details?id=com.co.civica.tucivica) | [Operator launch](https://www.metrodemedellin.gov.co/al-dia/noticias/metro-de-medell%C3%ADn-lanza-app-tu-c%C3%ADvica-y-el-portal-transaccional-c%C3%ADvica) (Dec 2026) confirms line status and estimated train arrivals. [FAQ](https://civica.metrodemedellin.gov.co/tu-civica) confirms network line status. No arrival interface or schema verified; payment/account services excluded. |
| Metro de Medellín | [com.movilixa.medellin](https://play.google.com/store/apps/details?id=com.movilixa.medellin) | [Operator announcement](https://www.metrodemedellin.gov.co/al-dia/noticias/descarga-la-nueva-app-del-metro-y-conectate-con-la-estacion-que-nos-sirve-a-todos) describes line status, planner and integrated routes; not evidence of live vehicle coordinates. |
| Muuf (Sonar Telematics) | [com.sonar.muuf](https://play.google.com/store/apps/details?hl=es_CO&id=com.sonar.muuf) | Describes live bus locations in Medellín/Rionegro, latest localized listing shows Dec 11 2026 update. Older listing dates differ; developer reply on [English listing](https://play.google.com/store/apps/details?hl=en&id=com.sonar.muuf) notes restricted access to bus realtime data. No current coverage, endpoint, vehicle IDs or GPS samples verified. [Vendor](https://sonaravl.com/es/transit). |
| District GTPC | [District 2025 management report, p. 309](https://www.medellin.gov.co/es/wp-content/uploads/2025/11/InfoGestionRdC-2025P-Consolidado-14112025.pdf#page=309) | Fleet management reports vehicle location and operational data; no public passenger API established. Do not access fleet management systems. |
| SIMOC / geodata | [SIMOC](https://www.medellin.gov.co/es/secretaria-de-movilidad/sistema-de-informacion-a-la-movilidad-del-ciudadano/), [ArcGIS](https://www.medellin.gov.co/servidormapas/rest/services/transporte/VM_Movilidad/MapServer), [MEData](https://www.medellin.gov.co/es/transparencia/medata/) | Route/stop and other mobility data; not verified realtime vehicle telemetry. |

At initial discovery no relevant APK/XAPK was found in the user's Library title search (Medellin, Metro de Medellín, Cívica, Muuf). Subsequent user upload of Tu Cívica 1.0.22 was examined offline: see [APK follow-up](tu-civica-apk.md). No native GTFS-RT endpoint verified. This is not a claim none exists.
Do not infer data transfer rights from rider-facing visibility. Both supplied APKs have subsequently been examined. Tu Cívica's dedicated line-info base and train proximity strings were identified, but no public arrival API was verified. [Muuf 2.0.1 follow-up](muuf-apk.md) documents a GraphQL backend and generated vehicle/route/ETA models; no live regional or vehicle response was verified. Only public passenger information; no authentication bypass, account/payment inspection or operational/admin endpoint probing.

## 2. Public line status endpoint — verified directly

The [operator homepage](https://www.metrodemedellin.gov.co/) returned HTTP 200 and exposes the same data-endpoint for mobile and desktop status widgets. Both published scripts fetch that endpoint without user credentials:
- `https://www.metrodemedellin.gov.co/hubfs/hub_generated/module_assets/1/145910843392/1773434634187/module_estado-lineas-mobile.min.js`
- `https://www.metrodemedellin.gov.co/hubfs/hub_generated/module_assets/1/143742957916/1773434698636/module_estado-lineas-desk.min.js`

GET `https://www.metrodemedellin.gov.co/_hcms/api/semaforos` on 2026-12-27 at 09:43:02 UTC (04:43:02 America/Bogota), HTTP 200, JSON 891 bytes, Cache-Control no-cache/no-store, server Date present, no Last-Modified or Age. No credentials. No polling.
Response: `ok`, `data.semaforos[]` (`lineaId`, `estado`), `data.estados[]` (`id`, `text`, `color`). No source timestamp, coordinates, trip or stop ID, station closures, detailed incident cause, incident ID or validity period. HTTP Date does not prove data freshness.
Sample: A, B, T, O, 1, 2 = status 2; H, J, K, L, M, P = status 53. Dictionary IDs 1, 2, 3, 41, 53, 54, 58, 59. 59 has a non-color label for a station/stop unavailable; no station ID. Preserve unknown statuses for review. No automatic GTFS-RT effect mapping.

## 3. Crosswalk against ColombiaTransit release

[Release](https://github.com/ColombiaTransit/gtfs-medellin/releases/tag/latest) rolling latest, published 2026-12-26 11:21:22 UTC. Asset latest_gtfs_pfaedle.zip, ID 946047853, 2,584,431 bytes. Download returned 200; SHA256 verified against GitHub metadata: `4d0c813e5713ade6cf81ed26beeff1faeab9d030a2b94ebaab98cfb2a2ac5670`.
Our processed static GTFS, not a new official realtime release. feed_version 2026-12-26, feed_start_date 20260101, feed_end_date 20271231. 12 routes, 110 stops, 68,445 trips; 17,845 trips on sample date (Domingo-Festivo). All source line codes matched uniquely, 11 exact route_short_name and one explicit alias T → T-A.

| API | route_id | Mode |
|---|---|---|
| A | LA | rail |
| B | LB | rail |
| H | LH | cable |
| J | LJ | cable |
| K | LK | cable |
| L | LL | cable |
| M | LM | cable |
| P | LP | cable |
| T | TA | tram |
| O | LO | bus |
| 1 | L1 | bus |
| 2 | L2 | bus |

## 4. GTFS-RT readiness and safeguards

- ServiceAlerts: strongest lead, **not production-ready**. Route-level candidates only. On 27 Dec all six red cable status signals occurred before their first scheduled trips. [Official opening hours](https://www.metrodemedellin.gov.co/usuarios) likewise put cable Sunday openings at 08:30/09:00. Do not mark a planned closure as an unplanned disruption. Green is not proof of actual operating vehicles, especially before opening. Calendar, exceptions, special schedules, source freshness and incident semantics must be checked. [December special schedules](https://www.metrodemedellin.gov.co/al-dia/noticias/el-metro-de-medell%C3%ADn-implementar%C3%A1-horarios-especiales-durante-la-temporada-decembrina).
- TripUpdates: new Tu Cívica arrival prediction feature confirmed by operator; no actual payload. Need station/direction, prediction time, GTFS trip matching (or defensible frequency-based approach), update timestamp and confidence. Do not synthesize trips from line status.
- VehiclePositions: no verified coordinates for Metro or Muuf in this audit. GTPC institutional data and Muuf are leads only.
- Colectivos: separate [static repository](https://github.com/ColombiaTransit/gtfs-medellin-colectivos), separate operators and identifiers. No bus crosswalk attempted without actual source route identifiers.
- No publisher approval, license for this endpoint, service agreement or redistribution basis verified. Request permission before production publication; establish refresh cadence, null/stale response and incident boundaries with operator.
- Further validation needs in-service repeat observations including a known disruption and recovery, respecting operator limits. No scheduled task or GTFS-RT output added. The offline tool's same-day static min/max span is a coarse screen, not proof of operation or incident; does not cover previous-day overnight services, gaps, deviations, special schedules not encoded in feed, nor future frequency templates.

### Reproduce offline

```sh
python3 research/tools/audit_line_status.py \
  --status-json research/evidence/2026-12-27-line-status-response.json \
  --gtfs /path/to/verified/release.zip \
  --observed-at 2026-12-27T09:43:02+00:00
python3 -m unittest discover -s research/tests -v
```

Files: static JSON status sample (public line status only), audit JSON (counts, mapping, coarse scheduling screen), offline Python auditor and unit tests. No vehicle identifiers or personal data collected. Release is mutable; compare digest before reproducing.

## Follow-up observations

See [2026-12-27 follow-up](realtime-followup.md) for two further status samples (all six cable lines changed to normal by 15:39 Colombia time), Muuf's official GTFS product information and posted terms, and the Colectivos frequency/crosswalk audit. No production feed or Muuf automated access.
