"""Run the academic pipeline and regenerate all report evidence."""
from pathlib import Path
import subprocess
import sys
import os
ROOT = Path(__file__).resolve().parent

def main():
    env = {**os.environ, "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS", "2")}
    steps = [
        ["generate_data.py"], ["main.py"],
        ["scripts/generate_artifacts.py"],
        ["-m", "unittest", "discover", "-s", "tests", "-v"],
        ["scripts/generate_report.py", "--tests-passed"],
        ["scripts/generate_dashboard.py", "--tests-passed"],
    ]
    for args in steps:
        print("\n> python " + " ".join(args), flush=True)
        subprocess.run([sys.executable, *args], cwd=ROOT, env=env, check=True)
    print("\nPipeline, testes, relatórios e dashboard concluídos.")

if __name__ == "__main__":
    main()
