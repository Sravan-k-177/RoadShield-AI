"""Build the exact Card 02 ZIP from a source/report allowlist, without raw USB data."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

project = Path(__file__).resolve().parent.parent
output = project / "submission/Card_02_RoadShield_AI.zip"
required = [
    "README.md", "DATA_CONTRACT.md", "STATUS.md", "FINAL_STATUS.md",
    "requirements.txt", ".env.example", ".gitignore",
    "run_experiment.py", "train_models.py", "optimize.py", "app.py",
    "data_manifest.json", "dataset_inventory.csv", "dataset_quality_report.md",
    "data/sources.md", "frontend/index.html", "configs/scenarios.json", "configs/corridor.json",
    "submission/idea_submission.md", "submission/Card_01_Idea_Submission.pdf",
    "submission/Card_01_Idea_Submission.docx", "submission/Card_04_Pitch_Deck.pptx",
    "submission/Card_04_Pitch_Deck.pdf", "submission/demo_script.md",
    "submission/demo_recording_checklist.md", "submission/dashboard_actual.png",
    "submission/verification_report.md",
]
files = [project / name for name in required]
for folder in ("roadshield", "backend", "scripts", "tests", "submission/sample_data"):
    files += [p for p in (project / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
files = sorted(set(files))
for file in files:
    relative = file.relative_to(project)
    if not file.exists() or file.is_symlink() or file.stat().st_size > 10 * 1024**2:
        raise RuntimeError(f"Unsafe, oversized or missing package member: {file}")
    if any(part in {".env", ".venv", ".git", "node_modules", ".."} for part in relative.parts):
        raise RuntimeError(f"Prohibited package member: {file}")
if output.exists():
    raise FileExistsError(f"Existing Card 02 ZIP is never overwritten: {output}")
with ZipFile(output, "x", ZIP_DEFLATED) as archive:
    for file in files:
        archive.write(file, file.relative_to(project))
with ZipFile(output) as archive:
    bad = archive.testzip()
    names = archive.namelist()
    if bad or len(names) != len(files) or any(name.startswith("/") or ".." in Path(name).parts for name in names):
        raise RuntimeError(f"Package verification failed: {bad}")
print(f"{output}: {len(files)} files, {output.stat().st_size} bytes")
