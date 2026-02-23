import argparse
import os
import urllib.request
from pathlib import Path


def download_csv(url: str, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as resp:
        out_path.write_bytes(resp.read())
    return out_path


def run(cmd: str) -> None:
    code = os.system(cmd)
    if code != 0:
        raise RuntimeError(f"Command failed ({code}): {cmd}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Hosted daily MLS -> Airtable pipeline")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    csv_url = os.getenv("MLS_SOURCE_CSV_URL", "").strip()
    csv_path = os.getenv("MLS_SOURCE_CSV_PATH", "data/inbox/latest_mls.csv").strip()

    if csv_url:
        print(f"Downloading MLS CSV from URL to {csv_path}")
        download_csv(csv_url, Path(csv_path))
    else:
        print(f"No MLS_SOURCE_CSV_URL configured; expecting local file at {csv_path}")

    dry = "--dry-run" if args.dry_run else ""
    run(f'python scripts/sync_mls_to_airtable.py --csv "{csv_path}" {dry}'.strip())
    run(f'python scripts/screen_and_promote.py --out "data/inbox/chicago_screen_results.csv" {dry}'.strip())

    print("Pipeline run complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
