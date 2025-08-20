
from __future__ import annotations
import logging
from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from .firewall_interface import FirewallInterface
from .models import FirewallRule

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback):
    """Set up OPNsense firewall rule switches."""
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]
    api = data["api"]

    entities = []
    if isinstance(coordinator.data, dict):
        rule_count = len(coordinator.data)
        _LOGGER.debug("Setting up %d firewall rule switches", rule_count)
        
        for uuid, rule in coordinator.data.items():
            # coordinator.data now contains FirewallRule objects
            if isinstance(rule, FirewallRule):
                entities.append(OPNsenseRuleSwitch(coordinator, api, uuid, rule))
            else:
                # Fallback for unexpected data types
                _LOGGER.warning("Rule %s has unexpected format (%s), skipping", uuid[:8], type(rule))
                
        _LOGGER.info("Successfully created %d firewall rule switch entities", len(entities))
    else:
        _LOGGER.error("Unable to set up switches: coordinator data is %s instead of dict", type(coordinator.data).__name__)
    
    async_add_entities(entities, update_before_add=True)

class OPNsenseRuleSwitch(CoordinatorEntity, SwitchEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, api: FirewallInterface, uuid: str, rule: FirewallRule):
        super().__init__(coordinator)
        self._api = api
        self._uuid = uuid
        self._attr_unique_id = f"opnsense_{uuid}"
        
        # Use FirewallRule's display name
        self._attr_name = rule.display_name

    @property
    def is_on(self) -> bool:
        rule = self.coordinator.data.get(self._uuid)
        if isinstance(rule, FirewallRule):
            return rule.enabled
        else:
            # Fallback for unexpected data types
            _LOGGER.warning("Rule %s has unexpected format in coordinator data", self._uuid[:8])
            return False

    @property
    def extra_state_attributes(self):
        """Return additional state attributes for the rule."""
        rule = self.coordinator.data.get(self._uuid)
        if isinstance(rule, FirewallRule):
            return rule.get_state_attributes()
        else:
            # Fallback for unexpected data types
            _LOGGER.warning("Rule %s has unexpected format in coordinator data", self._uuid[:8])
            return {
                "rule_uuid": self._uuid,
                "action": "unknown",
                "sequence": "unknown"
            }

    async def async_turn_on(self, **kwargs):
        rule_name = self._attr_name or f"Rule {self._uuid[:8]}"
        _LOGGER.debug("Enabling firewall rule: %s", rule_name)
        try:
            await self._api.async_set_rule_state(self._uuid, True)
            await self.coordinator.async_request_refresh()
        except Exception as e:
            _LOGGER.error("Failed to enable firewall rule '%s': %s", rule_name, str(e))
            raise

    async def async_turn_off(self, **kwargs):
        rule_name = self._attr_name or f"Rule {self._uuid[:8]}"
        _LOGGER.debug("Disabling firewall rule: %s", rule_name)
        try:
            await self._api.async_set_rule_state(self._uuid, False)
            await self.coordinator.async_request_refresh()
        except Exception as e:
            _LOGGER.error("Failed to disable firewall rule '%s': %s", rule_name, str(e))
            raise
