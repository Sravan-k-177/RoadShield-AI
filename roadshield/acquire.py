"""Small, verified public downloads. Never replace an existing file."""
import hashlib
import os
from pathlib import Path
from urllib.parse import urlparse

import requests

from .storage import free_bytes, location

HEADERS = {"User-Agent":"RoadShield-AI-research/0.1 (public dataset provenance)"}
RESERVE = 10 * 1024**3


def download(url: str, relative: str, max_bytes: int, publisher_md5: str | None = None) -> Path:
    if urlparse(url).scheme != "https":
        raise ValueError("HTTPS source required")
    if max_bytes <= 0 or free_bytes() - max_bytes < RESERVE:
        raise RuntimeError("USB free-space budget is insufficient")
    target = location(relative, True)
    if target.exists():
        raise FileExistsError(f"Existing USB file is never overwritten: {target}")
    temporary = location("tmp/" + target.name + ".part", True)
    if temporary.exists():
        raise FileExistsError(f"Existing partial download is never overwritten: {temporary}")
    md5 = hashlib.md5(usedforsecurity=False)
    written = 0
    try:
        with requests.get(url, headers=HEADERS, stream=True, timeout=(12, 60)) as response:
            response.raise_for_status()
            content_type = response.headers.get("content-type", "").lower()
            if "text/html" in content_type:
                raise ValueError("Publisher returned HTML, not a dataset")
            with temporary.open("xb") as output:
                for chunk in response.iter_content(256 * 1024):
                    if not chunk:
                        continue
                    written += len(chunk)
                    if written > max_bytes or free_bytes() < RESERVE:
                        raise RuntimeError("Download exceeded budget")
                    md5.update(chunk)
                    output.write(chunk)
        with temporary.open("rb") as stream:
            head = stream.read(512).lstrip().lower()
            if head.startswith((b"<!doctype html", b"<html")):
                raise ValueError("HTML disguised as a data file")
        if publisher_md5 and md5.hexdigest() != publisher_md5.removeprefix("md5:"):
            raise ValueError("Publisher checksum mismatch")
        os.link(temporary, target)
        temporary.unlink()
        return target
    except Exception:
        if temporary.exists():
            temporary.unlink()
        raise


def zenodo_indian_highway() -> Path:
    metadata = requests.get("https://zenodo.org/api/records/7773156",headers=HEADERS,timeout=20).json()
    expected = "Accdataset_hk_PS_BAEL_Combined.csv"
    file = next(f for f in metadata["files"] if f["key"] == expected)
    return download(file["links"]["self"],"data/raw/indian_highway_crashes/"+expected,
                    max_bytes=2*1024**2,publisher_md5=file["checksum"])

