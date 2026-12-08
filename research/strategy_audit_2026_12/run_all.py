"""Run every market-data analysis and save each output as Markdown.

Usage: python run_all.py [DATA_DIR] [OUT_DIR]

OUT_DIR defaults to DATA_DIR/results. Compare it with reference_output/, which holds the
outputs from the 8 December 2026 download the memo used.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import data_dir  # noqa: E402

SCRIPTS = ["instruments", "catalog_prices", "catalog_spread", "engine_replay", "timing_and_fees",
           "static_plans", "fee_cases", "risk_matched", "scenarios"]


def main() -> int:
    d = data_dir()
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else d / "results"
    out.mkdir(parents=True, exist_ok=True)
    flags = ["-I"] if sys.flags.isolated else []
    failed = []
    for name in SCRIPTS:
        proc = subprocess.run([sys.executable, *flags, str(HERE / f"{name}.py"), str(d)],
                              capture_output=True, text=True, encoding="utf-8")
        (out / f"{name}.md").write_text(proc.stdout, encoding="utf-8", newline="\n")
        print(f"{name:<16} {'ok' if proc.returncode == 0 else f'FAILED ({proc.returncode})'}")
        if proc.returncode:
            failed.append(name)
            print(proc.stderr[-2000:], file=sys.stderr)
    print(f"Outputs in {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
