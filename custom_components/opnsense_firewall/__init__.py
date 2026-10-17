
from __future__ import annotations
import logging
from datetime import timedelta
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from .const import DOMAIN, DEFAULT_UPDATE_INTERVAL, CONF_PORT
from .opnsense_api import OPNsenseAPI
from .firewall_interface import FirewallInterface

_LOGGER = logging.getLogger(__name__)
PLATFORMS: list[str] = ["switch"]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up OPNsense Firewall from a config entry."""
    host = entry.data["host"]
    _LOGGER.info("Setting up OPNsense Firewall integration for %s", host)
    
    api: FirewallInterface = OPNsenseAPI(
        host=host,
        username=entry.data["username"],
        password=entry.data["password"],
        verify_ssl=entry.data.get("verify_ssl", True),
        hass=hass,
        port=entry.data.get(CONF_PORT),
    )
    
    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"{DOMAIN}_{host}",
        update_method=api.async_get_rules,
        update_interval=timedelta(seconds=DEFAULT_UPDATE_INTERVAL),
    )
    
    # Perform initial data fetch
    await coordinator.async_config_entry_first_refresh()
    
    # Store the coordinator and API
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "api": api,
        "coordinator": coordinator,
    }
    
    # Set up platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    
    _LOGGER.info("OPNsense Firewall integration setup completed for %s", host)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    host = entry.data["host"]
    _LOGGER.info("Unloading OPNsense Firewall integration for %s", host)
    
    # Clean up the API connection
    data = hass.data[DOMAIN].pop(entry.entry_id)
    await data["api"].async_close()
    
    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    
    if unload_ok:
        _LOGGER.info("Successfully unloaded OPNsense Firewall integration for %s", host)
    
    return unload_ok
