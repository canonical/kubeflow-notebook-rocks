# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.
import subprocess

import pytest


@pytest.mark.parametrize("package", ["png", "reticulate", "shiny", "tidyverse"])
def test_import(rock_container, package):
    """Test that an R package loads in the rock's conda env."""
    subprocess.run(
        [
            "docker",
            "exec",
            "-e",
            "HOME=/home/jovyan",
            rock_container[1],
            "/opt/conda/bin/Rscript",
            "-e",
            f"library({package})",
        ],
        check=True,
    )
