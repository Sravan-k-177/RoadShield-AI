# Data sources and use

Accessed 20 December 2026. Files are stored only in the dedicated USB workspace. The portable submission includes metadata and metrics, not licensed raw files.

| Dataset | Source and licence | Status and use |
|---|---|---|
| Indian highway accidents | [Zenodo 10.5281/zenodo.7773156](https://zenodo.org/records/7773156), CC BY 4.0 | CSV downloaded with publisher MD5 check. Individual crash rows. Four serial numbers absent from the 3,257 published count, leaving 3,253 CSV rows. Severity inferred from casualty columns. Used for corridor holdout injury research. |
| Original Chennai trajectories | [Technion source](https://toledo.net.technion.ac.il/mixed-traffic-trajectory-data/) | Source lists two **XLSX** files and a PDF, despite the earlier description calling them CSV. The host timed out from this machine. Not used. Citation requested by publisher. |
| Reconstructed Chennai trajectories | [Zenodo 10.5281/zenodo.18341896](https://zenodo.org/records/18341896), CC BY 4.0 | Both XLSX parts and description downloaded with publisher MD5 checks. Used for empirical behaviour statistics and an unsuccessful IDM calibration check. |
| Kerala freight movements | [Mendeley Data 10.17632/3frvmbctjm.1](https://data.mendeley.com/datasets/3frvmbctjm/1), CC BY 4.0 | Public API file metadata confirms `Checkpost_row.xlsx`, 11,458,538 bytes, SHA-256 `db214cfa56bbe5638502b0adf577d6307a33fc8414e23478195a15d5368db47b`. The direct file endpoint returned HTTP 403; hourly coverage remains unverified. No demand model trained. |
| MoRTH 2024 tables | [OpenCity collection](https://data.opencity.in/dataset/road-accidents-in-india-2024), listed Public Domain | Tables exist, but direct CSV downloads returned HTTP 403 here. No table values or rates were fabricated. |
| OpenStreetMap | [ODbL licence and attribution](https://www.openstreetmap.org/copyright) | Small Overpass extract near Pune–Solapur downloaded. Contains 182 local-road elements. It did not contain a national highway in the queried box and was not used as the SUMO network. Road width, lane count and speed are often missing. © OpenStreetMap contributors. |
| UK STATS19 | [Department for Transport open data](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data), Open Government Licence v3.0 | 2024 collision, vehicle and casualty CSVs downloaded. Tables aggregated by collision ID before joining. Separate UK injury baseline trained. Excludes property-damage-only crashes. |
| Indian media-reported fatal crashes | [Mendeley Data 10.17632/bc5sv6wnd9.7](https://data.mendeley.com/datasets/bc5sv6wnd9/7), CC BY 4.0 | Listing and public file metadata verified, but processed attributes were not downloadable here. No file downloaded. Fatal-only media samples cannot estimate fatality probability. |
| SPT Chennai | [Chennai Traffic Data](https://www.chennaitrafficdata.com/how-to-access) | Website documents lateral trajectory fields. Its access page asks applicants to complete a Data Application Form and email it to the researcher; no immediately accessible tabular download was found. Deferred pending authorized access. |

The Ministry of Road Transport and Highways statistics are aggregate counts, not training rows. Driver stress, road-level freight origin-destination data, local hourly counts, actual resurfacing effects, construction costs and trauma accessibility remain unmeasured. The main SUMO corridor is a synthetic 3 km left-hand network with a village and freight approach and declared demand assumptions; it is not derived from the OSM extract.

## Technical basis and limits

- [PIARC Safe System principles](https://roadsafety.piarc.org/en/road-safety-management/4-safe-system-approach/safe-system-principles) describe a forgiving road environment that anticipates human error. [PIARC on self-explaining roads](https://roadsafety.piarc.org/en/planning-design-operation/designing-road-users/designing-safe-behavior) informs the human-centred design framing.
- [FHWA Surrogate Safety Assessment Model](https://www.fhwa.dot.gov/publications/research/safety/10020/index.cfm) describes microsimulation plus traffic conflict indicators such as TTC and PET. RoadShield's urgency/consequence score is its own documented heuristic and is not an FHWA injury model.
- [SUMO SSM documentation](https://sumo.dlr.de/docs/Simulation/Output/SSM_Device.html) defines supported simulator measures. RoadShield deduplicates reciprocal encounters, but SUMO reported internal junction geometry warnings in this corridor, so some crossing events may be missed. Lateral close passing, pedestrian and comprehensive opposing-traffic exposure are unsupported.
- The 2024 UK files remain a fixed research comparison even though the [Department for Transport page](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data) now lists 2025 as the most recent final full year. Mixing years or countries would change the study design.

## Units and fields used

Indian highway target `Accident_Severity_C` codes 1–4; observed casualty columns imply 1 fatal, 2 grievous, 3 minor, 4 no injury. The classifier uses hour, day, road, weather, intersection and vehicle fields. Casualty counts, severity labels, accident classification, collision nature, cause codes and record IDs are excluded from inputs.

Chennai reconstructed trajectory fields use metres for dimensions and positions, metres per second for velocity, and metres per second squared for acceleration. The first and second 15-minute periods are kept distinct in calibration. Rows with manual correction flags are excluded.

STATS19 casualty severity codes are 1 fatal, 2 serious, 3 slight. Road and weather codes require the [official data guide](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data) for interpretation. The UK model uses encoded categories and is never merged with Indian labels.

