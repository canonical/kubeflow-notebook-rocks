# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.
import subprocess

import pytest
import requests
import tenacity


def test_pebble_services(rock_container):
    """Test the rstudio-tidyverse service."""
    rock_services = rock_container[0].get_services()

    # verify rock service
    assert rock_services["rstudio-tidyverse"]
    assert rock_services["rstudio-tidyverse"]["startup"] == "enabled"


@pytest.mark.parametrize(
    "path",
    [
        "/usr/lib/rstudio-server/bin/rserver",
        "/opt/rsession.sh",
        "/opt/conda/bin/R",
        # pristine home contents, copied into HOME at startup
        "/tmp_home/jovyan/.bashrc",
    ],
)
def test_artifacts(rock_container, path):
    """Test that an artifact is in its correct location."""
    # -L follows symlinks, so a dangling link fails too
    subprocess.run(
        ["docker", "exec", rock_container[1], "ls", "-L", path],
        check=True,
    )


@tenacity.retry(
    stop=tenacity.stop_after_attempt(10), wait=tenacity.wait_fixed(3), reraise=True
)
def _rsession_environ(container_id):
    """Return the cwd and environment of the running rsession process."""
    # print the rsession cwd on the first line, then its NUL-separated environ one var per line
    script = 'P=$(pgrep -x rsession) && readlink /proc/$P/cwd && tr "\\0" "\\n" < /proc/$P/environ'
    output = subprocess.run(
        ["docker", "exec", container_id, "bash", "-c", script],
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    ).stdout.splitlines()
    # split each "KEY=VALUE" line on the first "=" only, as values may contain "="
    return output[0], dict(line.split("=", 1) for line in output[1:] if "=" in line)


@tenacity.retry(
    stop=tenacity.stop_after_attempt(5), wait=tenacity.wait_fixed(2), reraise=True
)
def _start_rsession():
    """Start an R session through the RStudio API, as the browser does."""
    session = requests.Session()
    # RStudio redirects unknown browsers to an "unsupported browser" page
    session.headers["User-Agent"] = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0 Safari/537.36"
    )
    # with --auth-none=1, this signs in as the server user and sets the CSRF token cookie
    session.get("http://0.0.0.0:8888/auth-sign-in?appUri=%2F").raise_for_status()
    response = session.post(
        "http://0.0.0.0:8888/rpc/client_init",
        headers={"X-RS-CSRF-Token": session.cookies["rs-csrf-token"]},
        json={"method": "client_init", "params": [], "clientId": "", "clientVersion": ""},
    )
    response.raise_for_status()
    assert "result" in response.json(), response.text


def test_rsession(rock_container):
    """Test that R sessions start and use the notebook home and the conda R."""
    _start_rsession()
    cwd, environ = _rsession_environ(rock_container[1])

    # the notebook home (PVC), not the passwd home of _daemon_
    assert cwd == "/home/jovyan"
    assert environ["HOME"] == "/home/jovyan"
    assert environ["R_HOME"] == "/opt/conda/lib/R"
    assert environ["RETICULATE_PYTHON_FALLBACK"] == "/opt/conda/bin/python"


def test_cran_repo(rock_container):
    """Test that the default CRAN repo serves binaries for the rock base."""
    script = '. /etc/os-release && /opt/conda/bin/Rscript -e "cat(getOption(\\"repos\\")[[\\"CRAN\\"]])" && echo " ${VERSION_CODENAME}"'
    repo, codename = subprocess.run(
        ["docker", "exec", rock_container[1], "bash", "-c", script],
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    ).stdout.split()
    assert f"/bin/linux/{codename}-" in repo
