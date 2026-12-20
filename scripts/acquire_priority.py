"""Idempotently acquire small accessible training datasets into the USB workspace."""
import argparse
import hashlib

import requests

from roadshield.acquire import HEADERS, download
from roadshield.inventory import write_manifest
from roadshield.storage import location, prepare_environment


def verified_or_download(relative, url, max_bytes, publisher_md5=None):
    target = location(relative, True)
    if target.exists():
        if not target.is_file() or target.stat().st_size > max_bytes:
            raise RuntimeError(f"Unexpected existing file: {target}")
        if publisher_md5:
            digest = hashlib.md5(target.read_bytes(), usedforsecurity=False).hexdigest()
            if digest != publisher_md5.removeprefix("md5:"):
                raise RuntimeError(f"Existing file checksum mismatch: {target}")
        print(f"Verified existing: {relative}")
    else:
        print(download(url, relative, max_bytes, publisher_md5))


def zenodo(record, mapping):
    response = requests.get(f"https://zenodo.org/api/records/{record}", headers=HEADERS, timeout=25)
    response.raise_for_status()
    files = {item["key"]: item for item in response.json()["files"]}
    for publisher_name, local_name in mapping.items():
        item = files[publisher_name]
        verified_or_download(local_name, item["links"]["self"], max(item["size"] * 2, 1024**2), item["checksum"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-uk", action="store_true", help="Also fetch three 2024 STATS19 files, about 49 MB")
    args = parser.parse_args()
    prepare_environment()
    zenodo("7773156", {"Accdataset_hk_PS_BAEL_Combined.csv":
        "data/raw/indian_highway_crashes/Accdataset_hk_PS_BAEL_Combined.csv"})
    zenodo("18341896", {
        "Reconstructed Chennai Trajectory Data Part 1 2.45-3.00 PM (updated).xlsx": "data/raw/chennai_trajectories/reconstructed_part1.xlsx",
        "Reconstructed Chennai Trajectory data Part 2 3.00-3.15 PM (updated).xlsx": "data/raw/chennai_trajectories/reconstructed_part2.xlsx",
        "Data description.pdf": "data/raw/chennai_trajectories/reconstructed_description.pdf"})
    if args.include_uk:
        base = "https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-"
        for table in ("collision", "vehicle", "casualty"):
            verified_or_download(f"data/raw/stats19/{table}-2024.csv", base+table+"-2024.csv", 35*1024**2)
    write_manifest()


if __name__ == "__main__":
    main()
