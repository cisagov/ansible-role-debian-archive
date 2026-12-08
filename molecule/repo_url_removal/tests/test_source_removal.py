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

            assert sourcelist_file.exists
            assert sourcelist_file.is_file
            assert not sourcelist_file.contains(repo_string)
