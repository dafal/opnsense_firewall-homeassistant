# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.2] - 2026-10-17

### Added
- Optional port field in the configuration flow for OPNsense instances not listening on the default port
- Duplicate detection: the same OPNsense URL can no longer be configured twice

### Changed
- Entry title and log messages now show the full URL, including the port

## [1.0.1] - 2025-08-20

### Added
- Abstract `FirewallInterface` for better testability and extensibility
- Structured data models with `FirewallRule` class and comprehensive validation
- Enhanced rule parsing with fallback handling for malformed data
- French translations for configuration flow
- Improved debug and info logging messages
- Better error handling with clearer user feedback

### Changed
- Refactored API layer to use abstract interface pattern
- More informative log messages with rule names instead of UUIDs
- Enhanced setup and unload logging
- Better validation error messages
- Updated pyopnsense dependency requirement to >=0.4.0

### Technical
- Introduced `models.py` with `FirewallRule` dataclass and enum types
- Added `firewall_interface.py` defining the contract for firewall operations
- Improved code organization and separation of concerns
- Enhanced type safety with comprehensive type annotations

## [1.0.0] - 2025-08-19

### Added
- Initial public release
- Firewall rule management through switch entities
- Enable/disable firewall rules from Home Assistant
- Rich entity attributes showing rule details:
  - Action indicators (Pass 🟢, Block 🔴, Reject 🚫)
  - Source and destination networks
  - Protocol information (IPv4, IPv6, IPv4+IPv6)
  - Traffic direction (In/Out)
  - Logging status with visual indicators
  - Interface assignments
  - Rule sequence numbers
- Configuration flow with validation
- pyopnsense library integration
- SSL certificate verification support
- Comprehensive error handling and user feedback
- HACS compatibility
- GitHub Actions for CI/CD validation

### Technical Details
- Built on pyopnsense library for reliable API communication
- Implements proper Home Assistant integration patterns
- Uses DataUpdateCoordinator for efficient data management
- Follows Home Assistant entity conventions
- Comprehensive debug logging for troubleshooting

### Documentation
- Complete README with installation and usage instructions
- Example automations and configurations
- Troubleshooting guide
- Entity attributes reference
- API requirements and setup instructions

[1.0.1]: https://github.com/dafal/opnsense_firewall-homeassistant/releases/tag/v1.0.1
[1.0.0]: https://github.com/dafal/opnsense_firewall-homeassistant/releases/tag/v1.0.0