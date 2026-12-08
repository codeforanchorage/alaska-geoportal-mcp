"""The server instructions in the deployed config.

Claude Code shows a client about the first 4,090 characters of a
server's instructions. Alaska's ran to 6,152, so the scope section (the
partner list, the federal layers that are not queryable here, the
withdrawn statewide parcels layer) never arrived.
"""

from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILES = ["config.yaml", "config-alaska-geoportal.yaml"]


def _instructions(name):
    with open(REPO_ROOT / name, encoding="utf-8") as f:
        return yaml.safe_load(f)["instructions"]


@pytest.mark.parametrize("config_name", CONFIG_FILES)
class TestInstructions:
    def test_they_fit_what_clients_show(self, config_name):
        assert len(_instructions(config_name)) < 4000

    @pytest.mark.parametrize(
        "fact",
        [
            "find_gis_content",
            "get_layer_schema",
            "layer_index",
            "aggregation_layer_index",
            "LIMITED COVERAGE",
            "TOTAL COUNT",
            "CLG_borough_POLY",
            "Unorganized Borough",
            "Shape__Area",
            "NO public statewide parcels layer",
            "lon FIRST",
            "BUFFER",
            "5,000 source",
            "PARTIAL",
            "FEDERAL",
            "NOT queryable",
            "READ-ONLY",
            "count_by_field",
            "distance and units",
        ],
    )
    def test_nothing_important_was_cut(self, config_name, fact):
        assert fact in _instructions(config_name)


def test_the_two_config_files_carry_the_same_instructions():
    """deploy.sh bundles config.yaml; the named copy is kept in step."""
    assert _instructions(CONFIG_FILES[0]) == _instructions(CONFIG_FILES[1])
