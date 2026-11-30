# v1.19 Release Notes

This document describes all new features and changes in the release. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Release Overview

- Major features or milestones

<!-- towncrier release notes start -->

## [v1.19.3 (2026-11-30)](https://github.com/networktocode/netutils/releases/tag/v1.19.3)

### Security

- [#GHSA-pmc7-66pj-9r9q](https://github.com/networktocode/netutils/security/advisories/GHSA-pmc7-66pj-9r9q) - Fixed a Jinja2 sandbox escape in the `ipaddress_address`, `ipaddress_interface` and `ipaddress_network` filters that allowed a template author to execute arbitrary code.
- Restricted the `hash_data` filter to the algorithms in `hashlib.algorithms_guaranteed`.
- Removed `tcp_ping` from the Jinja2 filters returned by `jinja2_convenience_function` because it let a template author open TCP connections from the rendering host.

## [v1.19.2 (2026-09-23)](https://github.com/networktocode/netutils/releases/tag/v1.19.2)

### Changed

- [#914](https://github.com/networktocode/netutils/issues/914) - Changed `sanitize_config_jinja` to render a filter's replacement as a Jinja template only when that filter sets `render_jinja` to `True`, rather than whenever the replacement contains any Jinja expression.

### Fixed

- [#914](https://github.com/networktocode/netutils/issues/914) - Fixed `sanitize_config_jinja` emitting `re.sub` backreferences literally when they appeared outside a Jinja expression, and rewriting those inside a `{% raw %}` block.

## [v1.19.1 (2026-08-26)](https://github.com/networktocode/netutils/releases/tag/v1.19.1)

### Fixed

- [#893](https://github.com/networktocode/netutils/issues/893) - Fixed the release process failing due to missing local environment invoke variable.

### Housekeeping

- Upgrade GitHub actions/checkout@v4 to @v7.

## [v1.19.0 (2026-08-25)](https://github.com/networktocode/netutils/releases/tag/v1.19.0)

### Added

- [#596](https://github.com/networktocode/netutils/issues/596) - Added a library mapping for `ncclient` which is used for NETCONF communication.
- [#765](https://github.com/networktocode/netutils/issues/765) - Add a Library Mapper for LibreNMS obtained values in order to map with existing network_drivers.
- [#832](https://github.com/networktocode/netutils/issues/832) - Add bit, Kbit, Mbit to normalize bandwidth utility.
- [#873](https://github.com/networktocode/netutils/issues/873) - Added Aruba AOS-CX support to the Netmiko and Hier Config library mappers.

### Fixed

- [#775](https://github.com/networktocode/netutils/issues/775) - Fixed platform mappings to reconcile Netmiko driver support.
- [#795](https://github.com/networktocode/netutils/issues/795) - Fixed the incorrect running configuration command for `aruba_os`.
- [#833](https://github.com/networktocode/netutils/issues/833) - Fixed typo in Ansible mappings for `dell_os10`.
- [#859](https://github.com/networktocode/netutils/issues/859) - Fixed config parser failing to parse more than three consecutive banners, which caused "Unable to parse banner end." errors on configs with many banners (e.g. Cisco IOS).

### Housekeeping

- [#oui-automation](https://github.com/networktocode/netutils/issues/oui-automation) - Fix OUI automation and CI workflow to auto format.
- Rebaked from the cookie `main`.
- Update the regex for OUI data file gathering.
