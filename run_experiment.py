"""Run the controlled corridor comparison or reprocess retained SSM logs."""
from roadshield.corridor import reprocess_existing, run_all
from roadshield.storage import location

if __name__ == "__main__":
    prior = location("results/corridor_run_summary.json")
    if prior.exists():
        reprocess_existing()
    else:
        run_all()
