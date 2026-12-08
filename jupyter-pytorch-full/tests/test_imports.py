# Copyright 2023 Canonical Ltd.
# See LICENSE file for licensing details.
import subprocess

import pytest


@pytest.mark.parametrize(
    "module",
    [
        # jupyter packages
        "jupyterlab",
        "notebook",
        "ipykernel",
        # pytorch packages
        "torch",
        "torchvision",
        "torchaudio",
        # kubeflow packages
        "kfp",
        "kfp_server_api",
        # common packages
        "bokeh",
        "cloudpickle",
        "dill",
        "ipympl",
        "ipywidgets",
        "jupyterlab_git",
        "matplotlib",
        "pandas",
        "sklearn",
        "skimage",
        "scipy",
        "seaborn",
        "xgboost",
        # mlflow package
        "mlflow",
    ],
)
def test_import(rock_container, module):
    """Test that a Python module imports in the rock's conda env."""
    subprocess.run(
        [
            "docker",
            "exec",
            rock_container[1],
            "/opt/conda/bin/python",
            "-c",
            f"import {module}",
        ],
        check=True,
    )
