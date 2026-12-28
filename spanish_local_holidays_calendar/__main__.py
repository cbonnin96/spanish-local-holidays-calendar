from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .changes import regions_affected_by
from .pipeline import CalendarPipeline
from .registry.cities import load_cities
from .registry.locales import load_locales
from .registry.region_sources import load_region_module_paths, load_region_sources

OUTPUT_DIR = Path("output")
RAW_BASE_URL = "https://raw.githubusercontent.com/cbonnin96/spanish-local-holidays-calendar/main/output"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="spanish_local_holidays_calendar")
    parser.add_argument(
        "--changed-files",
        type=Path,
        help="File listing changed repo paths, one per line. Only regenerate the regions they affect.",
    )
    args = parser.parse_args(argv)

    regions = None
    if args.changed_files is not None:
        changed_paths = args.changed_files.read_text(encoding="utf-8").splitlines()
        regions = regions_affected_by(changed_paths, load_region_module_paths())
        if regions is None:
            print("Changes touch shared code: regenerating every region.", file=sys.stderr)
        elif not regions:
            print("No region is affected by these changes: nothing to regenerate.", file=sys.stderr)
            return 0
        else:
            print(f"Regenerating only: {', '.join(sorted(regions))}.", file=sys.stderr)

    pipeline = CalendarPipeline(
        cities=load_cities(),
        locales=load_locales(),
        region_sources=load_region_sources(),
        output_dir=OUTPUT_DIR,
        raw_base_url=RAW_BASE_URL,
        regions=regions,
    )
    return pipeline.run()


if __name__ == "__main__":
    raise SystemExit(main())
