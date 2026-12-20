# RoadShield AI — Severity-Aware Human-Centred Road Infrastructure Optimization

**Road Safety Innovation Challenge and Hackathon 2027 · IIT Madras / CoERS / RBG Labs**

## 1. Theme

**Primary:** Safer Speeds on Rural Roads and Highways. **Secondary:** Protecting Two-Wheeler Riders and Pedestrians. Emergency accessibility is an intended future evaluation dimension. RoadShield's guiding question is how to design roads that forgive foreseeable human mistakes while preserving necessary passenger and freight movement.

## 2. Problem definition

Accident frequency alone hides consequence: a slow vehicle-only collision and a high-energy interaction involving a motorcycle or lorry have different injury potential. Indian highways and connecting roads mix through traffic, village access and varied vehicles, so resurfacing, widening or speed management can change both mobility and high-consequence conflict exposure. Authorities need comparisons that measure safety surrogates alongside trip completion and travel time, while exposing uncertainty and missing data.

## 3. Road users and place

The target context is an Indian rural highway with a settlement junction, branching village access and a freight approach. Motorcycle riders, pedestrians, passenger vehicles, buses, auto-rickshaws, light commercial vehicles and heavy trucks matter. The current 3 km proof of concept simulates six motorized classes, left-hand driving, day and assumed night freight demand. Pedestrians, schools, emergency vehicles and true local origin-destination patterns require field data and a later model version.

## 4. Proposed solution

RoadShield separates observed Indian crash records, observed Chennai trajectories, aggregated research context, declared traffic assumptions and executed SUMO outcomes. It builds a synthetic corridor, simulates a damaged-road baseline and four real network/behaviour changes, records SUMO SSM encounters and mobility, fits exploratory surrogate models, ranks designs under completion and space/cost assumptions, and re-simulates candidates on new seeds. The local dashboard shows measured comparisons, model validation and explicit limitations. No driver application is required; the long-term output is an infrastructure plan reviewed by engineers.

## 5. Novelty

The integration is severity-first and human-centred. Encounter urgency (TTC, PET or required deceleration) is combined with a transparent potential-consequence factor; it is **not** a fatality probability. Queues and travel time represent convenience proxies, not psychological stress. The pothole paradox is tested: a rough road can slow traffic yet harm comfort and access, while resurfacing can restore mobility and increase interaction energy. Freight and passenger outcomes remain separate. Candidates must be re-run in SUMO and have their cost and right-of-way assumptions exposed.

## 6. Road safety impact and actual proof of concept

Twenty comparable 3 km SUMO runs tested five designs in day and night freight scenarios with two seeds each; twelve further runs used fresh seeds for baseline, resurfacing and the selected candidate. All requested trips completed in the training comparisons, with zero teleports. In the day scenario, resurfacing reduced average passenger travel time from **246.7 s to 213.8 s** but increased the severity-weighted conflict proxy from **0.44 to 0.63 per 1,000 vehicle-seconds**. The widened design averaged **0.30** in the same proxy and **201.7 s** passenger travel time, but assumes **3.2 m** extra width and a high relative cost tier. Fresh-seed widening checks showed lower simulated burden than the baseline in both day and night scenarios. These are **simulation observations**, not demonstrated real-world injury reductions. SUMO reported junction geometry warnings, so some crossing conflicts may be missed.

## 7. Evidence

The [Indian highway crash research dataset](https://zenodo.org/records/7773156) supplied 3,253 parsed individual crash rows from two corridors; a corridor-holdout logistic baseline achieved severe-injury recall **0.799** and PR-AUC **0.536** against **0.506** test prevalence. It is not a nationwide model or a crash-occurrence model. Two [reconstructed Chennai trajectory files](https://zenodo.org/records/18341896) supplied empirical vehicle-class behaviour; an IDM fit failed held-out validation and was excluded from simulation calibration claims. A separate [UK STATS19 2024](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data) research baseline had PR-AUC **0.323** versus **0.240** prevalence and is not transferred to India. [MoRTH 2024 tables](https://data.opencity.in/dataset/road-accidents-in-india-2024) and [Kerala freight data](https://data.mendeley.com/datasets/3frvmbctjm/1) were source-checked, but their direct files returned HTTP 403 here; no figures or hourly demand were fabricated. OpenStreetMap extract © OpenStreetMap contributors, ODbL.

## 8. Feasibility, pilot and scale

The prototype runs locally with open-source Python and SUMO; the reviewed source and compact result summaries need no external USB. NHAI, Public Works Departments and district road safety units are possible pilot partners. A pilot must survey right-of-way and land constraints, obtain classified hourly counts and freight routes, map actual junction geometry and pedestrian desire lines, estimate Indian construction and maintenance costs, and validate SSM coverage and before/after safety outcomes. The widened candidate is **conditional**, not construction-ready. Reusable data contracts and scenario inputs allow expansion to other corridors after field validation; emergency accessibility, network diversion and driver stress remain future research.

