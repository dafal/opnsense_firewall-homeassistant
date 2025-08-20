
from __future__ import annotations
import asyncio
import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from .const import DOMAIN, CONF_VERIFY_SSL
from .opnsense_api import OPNsenseAPI

_LOGGER = logging.getLogger(__name__)

class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""

class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""

async def validate_input(hass: HomeAssistant, data):
    """Validate the user input allows us to connect."""
    api = OPNsenseAPI(
        host=data["host"],
        username=data["username"], 
        password=data["password"],
        verify_ssl=data.get(CONF_VERIFY_SSL, True),
        hass=hass,
    )
    
    try:
        # Test the connection by trying to get rules
        _LOGGER.debug("Testing connection to OPNsense at %s", data["host"])
        rules = await api.async_get_rules()
        rule_count = len(rules) if isinstance(rules, dict) else 0
        _LOGGER.info("Successfully connected to OPNsense at %s (%d rules found)", data["host"], rule_count)
    except Exception as exc:
        error_msg = str(exc).lower()
        if "authentication" in error_msg or "unauthorized" in error_msg or "401" in error_msg:
            _LOGGER.warning("Authentication failed for OPNsense at %s", data["host"])
            raise InvalidAuth from exc
        _LOGGER.error("Connection failed to OPNsense at %s: %s", data["host"], exc)
        raise CannotConnect from exc
    finally:
        await api.async_close()
    
    return {"title": f"OPNsense ({data['host']})"}

class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                # Normalize host: ensure scheme
                host = user_input["host"].strip()
                if not host.startswith("http://") and not host.startswith("https://"):
                    host = "https://" + host
                user_input["host"] = host.rstrip('/')
                
                # Validate the connection
                info = await validate_input(self.hass, user_input)
                return self.async_create_entry(title=info["title"], data=user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors["base"] = "invalid_auth"  
            except Exception:  # pylint: disable=broad-except
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
        
        data_schema = vol.Schema(
            {
                vol.Required("host"): str,
                vol.Required("username"): str,
                vol.Required("password"): str,
                vol.Optional(CONF_VERIFY_SSL, default=True): bool,
            }
        )
        return self.async_show_form(step_id="user", data_schema=data_schema, errors=errors)
