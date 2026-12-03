# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.
import subprocess

def test_pebble_services(rock_container):
    """Test the jupyter service and binary."""
    rock_services = rock_container[0].get_services()

    # verify rock service
    assert rock_services["jupyter"]
    assert rock_services["jupyter"]["startup"] == "enabled"

    # verify that artifacts are in correct locations
    subprocess.run(
        [
            "docker",
            "exec",
            rock_container[1],
            "ls",
            "/opt/conda/bin/jupyter",
        ],
        check=True,
    )


def test_pytorch_cuda(rock_container):
    """Test that PyTorch imports and reports the expected CUDA build."""
    result = subprocess.run(
        [
            "docker",
            "exec",
            rock_container[1],
            "/opt/conda/bin/python",
            "-c",
            "import torch; print(torch.version.cuda)",
        ],
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == "13.0"


def test_pip_install(rock_container):
    """
    Test the run user can pip install into /opt/conda.
    pyfiglet is just a small, dependency-free package.
    """
    python = [
        "docker", "exec", rock_container[1],
        "/opt/conda/bin/python",
    ]

    subprocess.run(
        python + [
            "-m", "pip", "install",
            "--prefix", "/opt/conda",
            "--force-reinstall",
            "--no-deps",
            "--no-cache-dir",
            "--disable-pip-version-check",
            "pyfiglet==1.0.2",
        ],
        check=True,
    )

    subprocess.run(
        python + [
            "-c",
            "import pyfiglet; "
            "from pathlib import Path; "
            "from importlib.metadata import version; "
            "assert version('pyfiglet') == '1.0.2'; "
            "assert Path(pyfiglet.__file__).resolve().is_relative_to(Path('/opt/conda')); "
            "assert pyfiglet.figlet_format('test').strip()",
        ],
        check=True,
    )
