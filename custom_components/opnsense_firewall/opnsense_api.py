
from __future__ import annotations
import asyncio
import logging
from typing import Dict, Any, Optional
from urllib.parse import urlsplit, urlunsplit
from pyopnsense.firewall import FirewallClient
from .firewall_interface import FirewallInterface
from .models import FirewallRule, parse_rules_dict

_LOGGER = logging.getLogger(__name__)

DEFAULT_PORTS = {"http": 80, "https": 443}


def build_url(host: str, port: Optional[int] = None) -> str:
    """Build the OPNsense URL from a host and an optional port.

    A port already present in the host takes precedence over the port argument.
    The scheme's default port is omitted from the resulting URL.
    """
    host = host.strip()
    if not host.startswith("http://") and not host.startswith("https://"):
        host = "https://" + host
    parts = urlsplit(host.rstrip("/"))
    netloc = parts.netloc
    if port and parts.port is None and DEFAULT_PORTS.get(parts.scheme) != port:
        netloc = f"{netloc}:{port}"
    return urlunsplit((parts.scheme, netloc, parts.path, "", ""))


class OPNsenseAPI(FirewallInterface):
    def __init__(self, host: str, username: str, password: str, verify_ssl: bool, hass, port: Optional[int] = None):
        base_url = f"{build_url(host, port)}/api"
        
        self._firewall_client = FirewallClient(
            api_key=username,
            api_secret=password,
            base_url=base_url,
            verify_cert=verify_ssl,
            timeout=20
        )
        self._hass = hass

    async def async_get_rules(self) -> Dict[str, FirewallRule]:
        loop = asyncio.get_event_loop()
        data = await loop.run_in_executor(None, self._firewall_client.get_automation_rules)
        
        # Process the API response and convert to FirewallRule objects
        raw_rules = {}
        
        if isinstance(data, dict) and "rows" in data:
            rows = data.get("rows", [])
            rule_count = len(rows)
            _LOGGER.debug("Retrieved %d firewall rules from OPNsense", rule_count)
            raw_rules = {row["uuid"]: row for row in rows if isinstance(row, dict) and "uuid" in row}
        elif isinstance(data, dict):
            _LOGGER.debug("Retrieved firewall rules in UUID dict format (%d rules)", len(data))
            raw_rules = data
        else:
            _LOGGER.warning("Unexpected data structure from OPNsense API, expected dict but got %s", type(data).__name__)
            return {}
        
        # Parse raw rules into FirewallRule objects
        try:
            parsed_rules = parse_rules_dict(raw_rules)
            _LOGGER.debug("Successfully parsed %d firewall rules into data models", len(parsed_rules))
            return parsed_rules
        except Exception as e:
            _LOGGER.error("Failed to parse firewall rules: %s", e)
            # Fallback: return empty dict rather than failing completely
            return {}

    async def async_set_rule_state(self, uuid: str, enable: bool):
        action = "enable" if enable else "disable"
        short_uuid = uuid[:8]
        _LOGGER.debug("Attempting to %s rule %s...", action, short_uuid)
        loop = asyncio.get_event_loop()
        
        try:
            # Get current rule status to determine if we need to toggle
            current_status = await loop.run_in_executor(None, self._firewall_client.get_rule_status, uuid)
            
            # The get_rule_status API returns nested data: {'rule': {'enabled': '1', ...}}
            rule_data = current_status.get("rule", {})
            current_enabled = rule_data.get("enabled") == "1"
            
            # Only toggle if the current state differs from desired state
            if current_enabled != enable:
                _LOGGER.info("Toggling firewall rule %s: %s -> %s", short_uuid, 
                           "enabled" if current_enabled else "disabled",
                           "enabled" if enable else "disabled")
                toggle_result = await loop.run_in_executor(None, self._firewall_client.toggle_rule, uuid)
                
                # Apply the changes
                await loop.run_in_executor(None, self._firewall_client.apply_rules)
                _LOGGER.info("Successfully %sd rule %s", action, short_uuid)
            else:
                _LOGGER.debug("Rule %s already %s, no action needed", short_uuid, action + "d")
            
        except Exception as e:
            _LOGGER.error("Failed to %s rule %s: %s", action, short_uuid, str(e))
            raise

    async def async_get_rule(self, uuid: str) -> FirewallRule:
        loop = asyncio.get_event_loop()
        raw_status = await loop.run_in_executor(None, self._firewall_client.get_rule_status, uuid)
        
        # Convert raw status to FirewallRule object
        try:
            return FirewallRule.from_opnsense_rule_status(raw_status)
        except Exception as e:
            _LOGGER.error("Failed to parse rule status for %s: %s", uuid[:8], e)
            raise

    async def async_close(self):
        # pyopnsense client doesn't require explicit cleanup
        pass
