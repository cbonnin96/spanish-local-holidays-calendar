import pytest

from spanish_local_holidays_calendar.changes import regions_affected_by
from spanish_local_holidays_calendar.registry.region_sources import load_region_module_paths

REGION_MODULES = {
    "Illes Balears": "spanish_local_holidays_calendar.sources.illes_balears",
    "Catalunya": "spanish_local_holidays_calendar.sources.catalunya",
    "Madrid": "spanish_local_holidays_calendar.sources.madrid",  # a plain-module source
}


def test_a_change_inside_one_source_package_affects_only_that_region():
    changed = [
        "spanish_local_holidays_calendar/sources/illes_balears/__init__.py",
        "spanish_local_holidays_calendar/sources/illes_balears/README.md",
    ]
    assert regions_affected_by(changed, REGION_MODULES) == {"Illes Balears"}


def test_a_plain_module_source_is_matched_too():
    changed = ["spanish_local_holidays_calendar/sources/madrid.py"]
    assert regions_affected_by(changed, REGION_MODULES) == {"Madrid"}


def test_changes_in_several_sources_affect_each_of_them():
    changed = [
        "spanish_local_holidays_calendar/sources/illes_balears/__init__.py",
        "spanish_local_holidays_calendar/sources/catalunya/__init__.py",
    ]
    assert regions_affected_by(changed, REGION_MODULES) == {"Illes Balears", "Catalunya"}


@pytest.mark.parametrize(
    "shared_path",
    [
        "spanish_local_holidays_calendar/pipeline.py",
        "spanish_local_holidays_calendar/sources/base.py",
        "spanish_local_holidays_calendar/registry/cities.json",
        "requirements.txt",
        ".github/workflows/update-calendar.yml",
    ],
)
def test_any_shared_change_affects_every_region(shared_path):
    changed = ["spanish_local_holidays_calendar/sources/illes_balears/__init__.py", shared_path]
    assert regions_affected_by(changed, REGION_MODULES) is None


def test_a_similarly_named_module_is_not_mistaken_for_a_source():
    changed = ["spanish_local_holidays_calendar/sources/illes_balears_extra.py"]
    assert regions_affected_by(changed, REGION_MODULES) is None


def test_paths_that_cannot_change_the_feeds_are_ignored():
    changed = [
        "",
        "tests/sources/test_illes_balears.py",
        "README.md",
        "docs/index.html",
        "output/illes-balears/palma.ca.ics",
        "spanish_local_holidays_calendar/sources/illes_balears/__init__.py",
    ]
    assert regions_affected_by(changed, REGION_MODULES) == {"Illes Balears"}


def test_only_ignorable_paths_affect_no_region():
    assert regions_affected_by(["tests/test_main.py", "  "], REGION_MODULES) == frozenset()


def test_every_registered_source_maps_to_its_own_directory():
    # Guards the module-path -> file-path mapping against the real registry.
    for region, module in load_region_module_paths().items():
        package_file = module.replace(".", "/") + "/__init__.py"
        assert regions_affected_by([package_file], {region: module}) == {region}
