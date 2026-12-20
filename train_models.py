"""Train the distinct observed-data and simulation models."""
import argparse
import subprocess
import sys

MODULES = {
    "indian": "roadshield.train_crash",
    "chennai": "roadshield.behaviour",
    "uk": "roadshield.train_uk",
    "corridor": "roadshield.corridor_surrogate",
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", choices=[*MODULES, "all"], default="all")
    choice = parser.parse_args().module
    for key in (MODULES if choice == "all" else [choice]):
        subprocess.run([sys.executable, "-m", MODULES[key]], check=True)
