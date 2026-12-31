"""Run all four finite mathematical checks. Requires only Python 3.10+."""

from pathlib import Path
from runpy import run_path


def main():
    root = Path(__file__).resolve().parent
    for script in ("selfcheck.py", "mixed.py", "equal.py", "weighted.py"):
        print(f"Checking {script}")
        run_path(str(root / script), run_name="__main__")
    print("All Study 276 finite mathematical checks passed.")


if __name__ == "__main__":
    main()
