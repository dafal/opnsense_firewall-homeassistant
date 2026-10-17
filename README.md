# OPNsense Firewall Integration for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/custom-components/hacs)
[![GitHub release](https://img.shields.io/github/release/dafal/opnsense_firewall-homeassistant.svg)](https://github.com/dafal/opnsense_firewall-homeassistant/releases)
[![License](https://img.shields.io/github/license/dafal/opnsense_firewall-homeassistant.svg)](LICENSE)

A Home Assistant custom integration to manage OPNsense firewall rules as switch entities.

## Features

- **Firewall Rule Management**: Enable/disable firewall rules directly from Home Assistant
- **Rich Entity Information**: View rule details, actions, source/destination, and more
- **Visual Indicators**: Clear icons for Pass (🟢), Block (🔴), and Reject (🚫) rules
- **Multi-language Support**: Available in English and French
- **pyopnsense Integration**: Built on the reliable pyopnsense library
- **SSL Support**: Configurable SSL verification for secure connections
- **Comprehensive Logging**: Clear debug and info messages for troubleshooting

## Installation

### HACS (Recommended)

1. Open HACS in Home Assistant
2. Click on "Integrations"
3. Click the three dots in the top right corner and select "Custom repositories"
4. Enter the repository URL: `https://github.com/dafal/opnsense_firewall-homeassistant`
5. Select "Integration" as the category
6. Click "Add"
7. Search for "OPNsense Firewall" and install

### Manual Installation

1. Copy the `custom_components/opnsense_firewall` folder to your Home Assistant `custom_components` directory
2. Restart Home Assistant
3. Go to Settings → Devices & Services → Add Integration
4. Search for "OPNsense Firewall"

## Configuration

### Prerequisites

1. **OPNsense API Access**: 
   - Go to System → Access → Users in your OPNsense web interface
   - Create a new user or edit existing user
   - Generate API key and secret under "API keys" section

### Setup

1. In Home Assistant, go to Settings → Devices & Services → Add Integration
2. Search for "OPNsense Firewall"
3. Enter your OPNsense details:
   - **Host**: Your OPNsense IP/hostname (e.g., `192.168.1.1` or `firewall.local`)
   - **Port** (optional): Port of the OPNsense web GUI/API (e.g., `8443`). Leave empty to use the default (443 for HTTPS, 80 for HTTP). A port given directly in the host (e.g., `firewall.local:8443`) takes precedence
   - **Username**: API key from OPNsense
   - **Password**: API secret from OPNsense  
   - **Verify SSL**: Enable if using valid SSL certificates

## Usage

After setup, you'll see:

- **Switch entities** for each firewall rule
- **Rich attributes** showing rule details:
  - Action type with visual indicators
  - Source and destination networks
  - Protocol (IPv4, IPv6, IPv4+IPv6)
  - Traffic direction (In/Out)
  - Logging status
  - Interface assignment
  - Rule sequence number

### Entity Examples

- `switch.opnsense_block_pc_gasp` - "Block PC Gasp" rule
- `switch.opnsense_pass_rule_200` - Pass rule #200

### Automation Examples

```yaml
# Enable a firewall rule
automation:
  - alias: "Enable Guest Network Rule"
    trigger:
      - platform: time
        at: "08:00:00"
    action:
      - service: switch.turn_on
        entity_id: switch.opnsense_guest_network_access

# Disable rule based on condition  
automation:
  - alias: "Block Suspicious Traffic"
    trigger:
      - platform: state
        entity_id: binary_sensor.intrusion_detected
        to: "on"
    action:
      - service: switch.turn_off
        entity_id: switch.opnsense_allow_external_access
```

## Entity Attributes

Each firewall rule switch includes these attributes:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `action_display` | Visual action indicator | 🟢 Pass, 🔴 Block, 🚫 Reject |
| `source` | Source network/host | `astlinux`, `192.168.1.0/24` |
| `destination` | Destination network | `any`, `wan_network` |
| `protocol` | IP protocol version | `IPv4`, `IPv6`, `IPv4+IPv6` |
| `direction` | Traffic direction | `In`, `Out` |
| `logging` | Logging status | 🔍 Enabled, 🔇 Disabled |
| `interface` | Network interface | `wan`, `lan`, `Any` |
| `sequence` | Rule order number | `100`, `200` |
| `rule_uuid` | Unique rule identifier | `6c789ee9-0f95-490f-996a...` |

## Troubleshooting

### Common Issues

**Integration won't load**: 
- Check that pyopnsense is properly installed
- Verify your OPNsense API credentials
- Ensure Home Assistant can reach your OPNsense host

**Rules not updating**:
- Check the Home Assistant logs for API errors
- Verify the API user has sufficient permissions in OPNsense
- Try reloading the integration

**SSL Connection Errors**:
- Try disabling SSL verification if using self-signed certificates
- Ensure the hostname matches your certificate if SSL verification is enabled

### Debug Logging

Add to your `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.opnsense_firewall: debug
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built on the excellent [pyopnsense](https://github.com/mtreinish/pyopnsense) library
- Inspired by the Home Assistant community's firewall management needs
- Thanks to the OPNsense project for their comprehensive API

## Changelog

### v1.0.0
- Initial public release
- Full firewall rule management (enable/disable)
- Rich entity attributes and visual indicators
- pyopnsense library integration
- SSL support and configuration flow
- Enhanced switch entity names and descriptions