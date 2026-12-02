# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.
import subprocess

import pytest


@pytest.mark.parametrize(
    "package,version",
    [
        ("pip", "26.1.1"),
        ("jupyterlab", "4.5.7"),
        ("notebook", "7.5.6"),
        ("torch", "2.12.0"),
        ("torchaudio", "2.11.0"),
        ("torchvision", "0.27.0"),
        ("bokeh", "3.9.0"),
        ("cloudpickle", "3.1.2"),
        ("dill", "0.4.1"),
        ("ipympl", "0.10.0"),
        ("matplotlib", "3.10.9"),
        ("numpy", "2.4.6"),
        ("pandas", "3.0.3"),
        ("scikit-image", "0.26.0"),
        ("scikit-learn", "1.8.0"),
        ("scipy", "1.17.1"),
        ("seaborn", "0.13.2"),
        ("xgboost", "3.2.0"),
        ("kfp", "2.16.1"),
        ("kubeflow", "0.4.0"),
        ("jupyterlab-git", "0.53.0"),
    ],
)
def test_package_version(rock_container, package, version):
    """Test packages can be imported and match the pinned versions."""
    module = {
        "scikit-image": "skimage",
        "scikit-learn": "sklearn",
        "jupyterlab-git": "jupyterlab_git",
    }.get(package, package)
    result = subprocess.run(
        [
            "docker",
            "exec",
            rock_container[1],
            "/opt/conda/bin/python",
            "-c",
            f"import {module}; "
            f"from importlib.metadata import version; "
            f"print(version('{package}'))",
        ],
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    # Split due to torch version having a +cuXXX suffix
    assert result.stdout.strip().split("+", 1)[0] == version
