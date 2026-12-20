# Dataset quality report

Generated from files currently in the dedicated USB workspace.

## indian_highway

Status: downloaded. Licence: CC BY 4.0.
Coverage: Pune-Solapur and Barwa-Adda-Panagarh, India; 2013-2019.

- data/raw/indian_highway_crashes/Accdataset_hk_PS_BAEL_Combined.csv: 3253 rows; 254384 bytes; 35 columns; no file-level error.
- Most missing fields: Causes_D5 3253, Remarks 3253, Nature_of_Accident_B3 3252, Vehicle_Type_Involved_J_V4 3252, Causes_D4 3249.
- Limitation: CSV has 3,253 rows versus 3,257 published observations.
- Limitation: Two corridors only.
- Limitation: Severity mapping inferred from casualty counts.
- Limitation: Date field has unverified outliers.

## chennai_original

Status: source_host_timeout. Licence: Citation requested; redistribution terms not confirmed.
Coverage: Chennai urban arterial; 2014-02-13, two 15-minute periods.

- Limitation: Publisher host timed out.
- Limitation: Publisher files are XLSX, not CSV.

## chennai_reconstructed

Status: downloaded. Licence: CC BY 4.0.
Coverage: Chennai urban arterial; 2014-02-13, two 15-minute periods.

- data/raw/chennai_trajectories/reconstructed_description.pdf: None rows; 106461 bytes; 0 columns; no file-level error.
- data/raw/chennai_trajectories/reconstructed_part1.xlsx: 57494 rows; 6350653 bytes; 12 columns; no file-level error.
- Most missing fields: VehicleNumber 0, VehicleType 0, Time 0, Length 0, Width 0.
- data/raw/chennai_trajectories/reconstructed_part2.xlsx: 55156 rows; 6091931 bytes; 12 columns; no file-level error.
- Most missing fields: VehicleNumber 0, VehicleType 0, Time 0, Length 0, Width 0.
- Limitation: Reconstructed data, not original raw trajectories.
- Limitation: Two adjacent afternoon periods only.
- Limitation: IDM fit failed held-out constant baseline.

## kerala_freight

Status: public_file_HTTP_403. Licence: CC BY 4.0.
Coverage: Kerala check posts; Historical; inspect file.

- Limitation: Public file metadata and SHA-256 visible, but direct download returned HTTP 403.
- Limitation: Hourly and origin-destination coverage unverified.

## morth_2024

Status: OpenCity_direct_download_HTTP_403. Licence: Public Domain per OpenCity listing.
Coverage: India; 2024 (some tables compare 2023).

- Limitation: OpenCity direct CSV endpoint returned HTTP 403.
- Limitation: Aggregate counts cannot train an individual injury classifier.

## stats19_2024

Status: downloaded. Licence: Open Government Licence v3.0.
Coverage: Great Britain; 2024.

- data/raw/stats19/casualty-2024.csv: 128272 rows; 10439101 bytes; 24 columns; no file-level error.
- Most missing fields: collision_index 0, collision_year 0, collision_ref_no 0, vehicle_reference 0, casualty_reference 0.
- data/raw/stats19/collision-2024.csv: 100927 rows; 19208488 bytes; 44 columns; no file-level error.
- Most missing fields: collision_index 0, collision_year 0, collision_ref_no 0, location_easting_osgr 0, location_northing_osgr 0.
- data/raw/stats19/vehicle-2024.csv: 183514 rows; 20296911 bytes; 32 columns; no file-level error.
- Most missing fields: collision_index 0, collision_year 0, collision_ref_no 0, vehicle_reference 0, vehicle_type 0.
- Limitation: Great Britain only.
- Limitation: Police-reported injury collisions only; no property-damage-only outcomes.

## osm_corridor

Status: downloaded. Licence: ODbL 1.0.
Coverage: Selected Indian corridor; Download date.

- data/raw/osm/pune_solapur_bbox_2026-12-20.json: 182 rows; 56659 bytes; 5 columns; no file-level error.
- Limitation: Small bounding box has local roads but no national highway.
- Limitation: Missing width, lane and speed attributes.
- Limitation: Not used as SUMO network.

## indian_fatal_media

Status: public_file_access_unverified. Licence: CC BY 4.0.
Coverage: India; 2022-2023.

- Limitation: Public file metadata visible, but processed attributes were not downloadable.
- Limitation: Fatal-only media selection cannot estimate fatality probability.

## spt_chennai

Status: access_application_required. Licence: Access application required; redistribution not confirmed.
Coverage: Chennai, India; Not verified.

- Limitation: Data Application Form and researcher contact required; no public tabular file downloaded.

## kerala_police

Status: not_integrated. Licence: Public statistics; reuse terms not verified.
Coverage: Kerala, India; Public reporting years.

- Limitation: Public reports were not integrated into this prototype.

## freight_passenger_context

Status: no_route_level_counts. Licence: Source-specific terms to verify.
Coverage: India; Varies.

- Limitation: No route-level hourly origin-destination observations acquired.

## sumo_corridor

Status: generated_locally. Licence: Project-generated outputs.
Coverage: Synthetic 3 km local corridor; Two 180-second demand scenarios.

- results/simulation_training_dataset.csv: 20 rows; 5085 bytes; 35 columns; no file-level error.
- Most missing fields: run_id 0, intervention 0, scenario 0, seed 0, network_length_m 0.
- Limitation: Synthetic traffic demand and idealized geometry.
- Limitation: SSM reported junction crossing geometry warnings.
- Limitation: Simulation outputs are not field-validated injury outcomes.
