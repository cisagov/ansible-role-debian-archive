"""Module containing the tests for the default scenario."""

# Standard Python Libraries
import os

# Third-Party Libraries
import pytest
import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ["MOLECULE_INVENTORY_FILE"]
).get_hosts("all")


@pytest.mark.parametrize(
    "target_codename,repo_string", [("bullseye", "security.debian.org")]
)
def test_repo_url_removed(host, target_codename, repo_string):
    """Verify that an outdated apt repository URL has been removed."""
    distribution = host.system_info.distribution
    codename = host.system_info.codename

    supported_distributions = ["debian"]

    # The archive package repos should be present for any Debian release
    # found in supported_releases.
    if distribution in supported_distributions:
        if codename == target_codename:
            sourcelist_file = host.file("/etc/apt/sources.list.d/archive.list")
            sourcelist_file_bak = host.file("/etc/apt/sources.list.d/archive.list.bak")

            assert sourcelist_file.exists
            assert sourcelist_file.is_file
            assert not sourcelist_file.contains(
                repo_string
            ), f"{sourcelist_file.content_string} contains {repo_string}"

            assert sourcelist_file_bak.exists
            assert sourcelist_file_bak.is_file
            assert sourcelist_file_bak.contains(
                repo_string
            ), f"{sourcelist_file_bak.content_string} does not contain {repo_string}"

            assert sourcelist_file.content_string != sourcelist_file_bak.content_string
