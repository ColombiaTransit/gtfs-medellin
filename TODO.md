# TODO

## Stadsbussen ontbreken: luchthaven Olaya Herrera en Terminal del Sur sluiten niet aan

**Gevonden 7 december 2026** bij het testen van reisadviezen in OTP (otp-docker, `ct bench bogota-medellin`).

De feed bevat 12 routes met ±111 haltes (metro, metrocable en enkele andere lijnen), geen stadsbussen. Daardoor:

- Van **Olaya Herrera (EOH)** en **Terminal del Sur** (liggen naast elkaar) is er geen OV naar het centrum, behalve lopen naar een metrostation (Industriales/Poblado, ±1,5–2 km). Toen OTP's loopoverstap op 15 minuten stond, gaf Bogotá–Medellín een omweg: vlucht naar EOH, bus Terminal del Sur → El Retiro en terug naar Terminal del Norte, dan metro A (409 min). Opgelost met `maxTransferDuration` 20m in otp-docker, maar het blijft een lange looptocht.
- OTP meldt 29 haltes als `StopNotLinkedForTransfers` (geen andere halte met andere lijnen op loopafstand), o.a. metrostations Aguacatala, Ayurá, Envigado, Itagüí, La Estrella, Sabaneta, Niquía, Madera, Bello, Tricentenario, Estadio, Suramericana, Poblado, Parque Arví en haltes als Barrio Laureles en Corredor de la 80. Met stadsbussen in de feed hebben die wel overstappen.

### Te doen

- [ ] Uitzoeken waar een GTFS van de **stadsbussen** van Medellín en de Valle de Aburrá te halen is (buses integrados/alimentadores van Metro, TPM-busroutes, AMVA open data, Moovit-afleiding zoals bij de andere steden) en die toevoegen, hier of als aparte feed.
- [ ] Eerst de lijnen die de belangrijkste gaten dichten: Olaya Herrera / Terminal del Sur → centrum/metro, Terminal del Norte, en de aansluitende buses integrados bij de metrocable-stations.
- [ ] Na toevoegen: `ct bench bogota-medellin` en `medellin-metrocable` opnieuw draaien en het data-importrapport (`StopNotLinkedForTransfers` voor `medellin:`) nakijken.
