"""Module containing the tests for the default scenario."""

# Standard Python Libraries
import os

# Third-Party Libraries
import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ["MOLECULE_INVENTORY_FILE"]
).get_hosts("all")


def test_archive(host):
    """Verify that the archive package repositories were added."""
    distribution = host.system_info.distribution
    codename = host.system_info.codename

    supported_distributions = ["debian"]
    # List all supported releases here
    supported_releases = ["buster", "bullseye"]

    # The archive package repos should be present for any Debian release
    # found in supported_releases.
    if distribution in supported_distributions:
        cmd = host.run("apt update")
        assert cmd.rc == 0

        if codename in supported_releases:
            assert f"archive.debian.org/debian {codename}" in cmd.stdout
        else:
            assert f"archive.debian.org/debian {codename}" not in cmd.stdout


def test_bullseye_sourcelist(host):
    """Verify the security updates on Debian Bullseye."""
    distribution = host.system_info.distribution
    codename = host.system_info.codename
    security_domain = "security.debian.org"

    target_file = "/etc/apt/sources.list.d/archive.list"
    backup_file = f"{target_file}.bak"

    if distribution == "debian" and codename == "bullseye":
        sourcelist_file = host.file(target_file)
        sourcelist_backup = host.file(backup_file)
        assert sourcelist_file.exists
        assert sourcelist_file.is_file

        assert sourcelist_backup.exists
        assert sourcelist_backup.is_file

        assert not sourcelist_file.contains(
            security_domain
        ), f"{security_domain} found in {sourcelist_file.content_string}"
        assert sourcelist_backup.contains(
            security_domain
        ), f"{security_domain} not found in {sourcelist_backup.content_string}"
        # Intentional failure for debugging
        assert sourcelist_file.content_string == sourcelist_backup.content_string
