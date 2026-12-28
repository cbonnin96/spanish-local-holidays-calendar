from __future__ import annotations

from collections.abc import Iterable

# Paths that can change the generated feeds: keep in sync with the `paths:`
# filter on the push trigger in .github/workflows/update-calendar.yml.
# Anything else (tests, docs, READMEs at the repo root) is ignored.
GENERATION_PATH_PREFIX = "spanish_local_holidays_calendar/"
GENERATION_FILES = frozenset({"requirements.txt", ".github/workflows/update-calendar.yml"})


def regions_affected_by(changed_paths: Iterable[str], region_modules: dict[str, str]) -> frozenset[str] | None:
    """Which regions' calendars a set of changed repo paths can affect.

    A path inside a region's own source module (e.g.
    `spanish_local_holidays_calendar/sources/illes_balears/__init__.py`)
    affects only that region. Any other path -- shared code like the
    pipeline, the registries, requirements.txt, the workflow -- could affect
    every region, so returns None, meaning "all of them". Paths that can't
    change the feeds at all (tests, docs) are ignored.
    """
    module_prefixes = {region: module.replace(".", "/") for region, module in region_modules.items()}
    affected: set[str] = set()
    for path in changed_paths:
        path = path.strip()
        if not path or not (path.startswith(GENERATION_PATH_PREFIX) or path in GENERATION_FILES):
            continue
        region = next(
            (
                region
                for region, prefix in module_prefixes.items()
                if path == f"{prefix}.py" or path.startswith(f"{prefix}/")
            ),
            None,
        )
        if region is None:
            return None
        affected.add(region)
    return frozenset(affected)
