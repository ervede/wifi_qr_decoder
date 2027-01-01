# Changelog

All notable changes to this project will be documented here.

Add changes under **Unreleased**. The release workflow moves them to the new version, or lists the commits if nothing was added.

## Unreleased

## [2.0.0](https://github.com/ervede/wifi_qr_decoder/releases/tag/v2.0.0) - 2027-01-01

### Added
- Dashboard card with the QR code, network name and password. The password is hidden behind a show button and can be copied. It is included in the integration and appears in the **Add card** dialog.

### Changed
- The minimum Home Assistant version is now 2024.7.
- README updated for the latest versions: requirements, entity IDs, sensor states, the `force_decode` action and troubleshooting.

## [1.0.13](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.13) - 2027-01-01

### Fixed
- `CHANGELOG.md` covers all past releases and is updated automatically with each new one.

## [1.0.12](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.12) - 2027-01-01

### Added
- Sensors update by themselves when the QR code image changes, for example after a password change in UniFi.
- Any `image.*` entity with a WiFi QR code can be used, not only the ones from UniFi.
- Automated tests.

### Changed
- The image is read directly inside Home Assistant instead of being downloaded through the external or internal URL.
- Sensors become unavailable when the image can't be read. The `no_image` and `no_picture` statuses were removed.

### Fixed
- Passwords and network names containing `;`, `:`, `,`, `"` or `\` are decoded correctly.
- Setup keeps retrying until the image is available, instead of giving up after 30 seconds.

### Security
- The decoded QR code text, which includes the password, is no longer written to the debug log.

## [1.0.11](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.11) - 2027-01-01

### Changed
- The minimum Home Assistant version is now 2023.10. Older versions would store the WiFi password in the recorder database.
- Installation instructions and links updated for the Home Assistant Marketplace.

### Fixed
- Releases now contain the correct version number. Versions 1.0.3 to 1.0.10 reported an earlier version after installation.

## [1.0.10](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.10) - 2027-01-01

### Changed
- **Breaking:** the password sensor state is now masked (`********`). Replace `states('sensor.<ssid>_password')` with `state_attr('sensor.<ssid>_password', 'password')`.
- Installation instructions cover the Marketplace, which replaces HACS in Home Assistant 2026.11.

### Security
- The WiFi password is kept out of history, the logbook and the recorder database. Passwords recorded by earlier versions stay there until you purge them.

## [1.0.9](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.9) - 2026-10-20

### Added
- Brand icon.

### Fixed
- Errors reported by HACS and Home Assistant validation in `manifest.json`, `hacs.json` and the configuration schema.

## [1.0.8](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.8) - 2026-10-20

### Added
- Automatic HACS and Home Assistant (hassfest) validation.
- Status badges in the README.

## [1.0.7](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.7) - 2026-01-07

### Changed
- Release notes are generated from the commits in each release.

## [1.0.6](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.6) - 2026-01-07

### Fixed
- Setup waits up to 30 seconds for the UniFi integration to load.

## [1.0.5](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.5) - 2026-01-06

### Changed
- Updated installation instructions.

## [1.0.4](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.4) - 2026-01-06

### Added
- Release notes template and changelog file.

## [1.0.3](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.3) - 2026-01-06

### Added
- Automatic releases.
- Button in the README to open the repository in HACS.

## [1.0.2](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.2) - 2026-01-06

### Added
- HACS support. The integration files moved to `custom_components/wifi_qr_decoder/`.

## [1.0.0](https://github.com/ervede/wifi_qr_decoder/releases/tag/v1.0.0) - 2026-01-06

### Added
- First release: SSID, password and decode status sensors from a WiFi QR code image, support for multiple networks, and the `wifi_qr_decoder.force_decode` service.
