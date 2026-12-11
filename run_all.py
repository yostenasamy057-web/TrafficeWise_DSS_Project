"""Runs the WHOLE project with one command:   python run_all.py

    Step 1  Stage 5  ->  python main.py                   (AHP + TOPSIS, 28 validation checks, Excel comparison)
    Step 2  Stage 6  ->  python stage6_main.py --all      (Tasks 6.1 - 6.7, each one validated)

It stops at the first step that fails. This file only starts the two existing programs; it contains no calculation."""
import subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = [("STAGE 5 - AHP + TOPSIS", ["main.py"]),
         ("STAGE 6 - Tasks 6.1 to 6.7", ["stage6_main.py", "--all"])]

def main():
    for i, (title, args) in enumerate(STEPS, 1):
        print(f"\n{'#' * 70}\n# STEP {i} of {len(STEPS)}: {title}\n{'#' * 70}", flush=True)
        code = subprocess.run([sys.executable, *args], cwd=HERE).returncode
        if code != 0:
            print(f"\nSTOPPED: step {i} ({title}) failed (exit code {code}). The next steps were not run.", flush=True)
            return code
    print("\n" + "=" * 70 + "\nEVERYTHING PASSED: Stage 5 and Stage 6 (Tasks 6.1 - 6.7) ran and passed all validation checks.\n" + "=" * 70)
    return 0

if __name__ == "__main__":
    sys.exit(main())
