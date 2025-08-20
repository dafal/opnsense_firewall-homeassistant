from __future__ import annotations
import logging
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, Union
from enum import Enum

_LOGGER = logging.getLogger(__name__)


class ActionType(Enum):
    """Firewall rule action types."""
    PASS = "pass"
    BLOCK = "block" 
    REJECT = "reject"
    
    @classmethod
    def from_string(cls, value: str) -> ActionType:
        """Create ActionType from string value."""
        if not value:
            return cls.PASS
        try:
            return cls(value.lower())
        except ValueError:
            _LOGGER.warning("Unknown action type '%s', defaulting to PASS", value)
            return cls.PASS


class ProtocolType(Enum):
    """IP protocol types."""
    IPV4 = "inet"
    IPV6 = "inet6"
    IPV4_IPV6 = "inet46"
    
    @classmethod
    def from_string(cls, value: str) -> Optional[ProtocolType]:
        """Create ProtocolType from string value."""
        if not value:
            return None
        try:
            return cls(value.lower())
        except ValueError:
            _LOGGER.warning("Unknown protocol type '%s'", value)
            return None
    
    def display_name(self) -> str:
        """Get human-readable protocol name."""
        mapping = {
            self.IPV4: "IPv4",
            self.IPV6: "IPv6", 
            self.IPV4_IPV6: "IPv4+IPv6"
        }
        return mapping.get(self, str(self.value))


class DirectionType(Enum):
    """Traffic direction types."""
    IN = "in"
    OUT = "out"
    
    @classmethod
    def from_string(cls, value: str) -> Optional[DirectionType]:
        """Create DirectionType from string value."""
        if not value:
            return None
        try:
            return cls(value.lower())
        except ValueError:
            _LOGGER.warning("Unknown direction type '%s'", value)
            return None


@dataclass
class FirewallRule:
    """Structured representation of a firewall rule.
    
    This data model provides a consistent interface for firewall rules,
    handling the various data formats returned by different APIs and
    providing type safety and validation.
    """
    
    # Core identifiers
    uuid: str
    description: str = ""
    
    # Rule configuration
    enabled: bool = False
    action: ActionType = ActionType.PASS
    sequence: Optional[str] = None
    
    # Network configuration
    source_net: str = ""
    destination_net: str = ""
    protocol: Optional[ProtocolType] = None
    direction: Optional[DirectionType] = None
    interface: str = ""
    
    # Logging and monitoring
    log_enabled: bool = False
    
    # Raw data for debugging/extension
    raw_data: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, rule_data: Dict[str, Any]) -> FirewallRule:
        """Create FirewallRule from dictionary data.
        
        Args:
            rule_data: Dictionary containing rule information from API
            
        Returns:
            FirewallRule instance with parsed and validated data
        """
        if not isinstance(rule_data, dict):
            raise ValueError(f"Expected dict, got {type(rule_data)}")
        
        uuid = rule_data.get("uuid", "")
        if not uuid:
            raise ValueError("Rule must have a UUID")
        
        # Parse boolean values (OPNsense uses "1"/"0" strings)
        enabled = rule_data.get("enabled", "0") == "1"
        log_enabled = rule_data.get("log", "0") == "1"
        
        # Parse enum values
        action = ActionType.from_string(rule_data.get("action", ""))
        protocol = ProtocolType.from_string(rule_data.get("ipprotocol", ""))
        direction = DirectionType.from_string(rule_data.get("direction", ""))
        
        return cls(
            uuid=uuid,
            description=rule_data.get("description", ""),
            enabled=enabled,
            action=action,
            sequence=rule_data.get("sequence"),
            source_net=rule_data.get("source_net", ""),
            destination_net=rule_data.get("destination_net", ""),
            protocol=protocol,
            direction=direction,
            interface=rule_data.get("interface", ""),
            log_enabled=log_enabled,
            raw_data=rule_data.copy()
        )
    
    @classmethod
    def from_opnsense_rule_status(cls, status_data: Dict[str, Any]) -> FirewallRule:
        """Create FirewallRule from OPNsense rule status format.
        
        Args:
            status_data: Data in format {'rule': {'enabled': '1', ...}}
            
        Returns:
            FirewallRule instance
        """
        if not isinstance(status_data, dict):
            raise ValueError(f"Expected dict, got {type(status_data)}")
        
        rule_data = status_data.get("rule", {})
        if not isinstance(rule_data, dict):
            raise ValueError("Invalid rule status format")
        
        return cls.from_dict(rule_data)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert FirewallRule back to dictionary format.
        
        Returns:
            Dictionary representation suitable for API responses
        """
        return {
            "uuid": self.uuid,
            "description": self.description,
            "enabled": "1" if self.enabled else "0",
            "action": self.action.value,
            "sequence": self.sequence,
            "source_net": self.source_net,
            "destination_net": self.destination_net,
            "ipprotocol": self.protocol.value if self.protocol else "",
            "direction": self.direction.value if self.direction else "",
            "interface": self.interface,
            "log": "1" if self.log_enabled else "0"
        }
    
    @property
    def short_uuid(self) -> str:
        """Get shortened UUID for display purposes."""
        return self.uuid[:8] if self.uuid else "unknown"
    
    @property
    def display_name(self) -> str:
        """Get display name for the rule."""
        if self.description:
            return self.description
        elif self.action and self.sequence:
            return f"{self.action.value.title()} Rule #{self.sequence}"
        else:
            return f"Rule {self.short_uuid}"
    
    @property
    def action_display(self) -> str:
        """Get action with emoji for display."""
        action_icons = {
            ActionType.PASS: "🟢 Pass",
            ActionType.BLOCK: "🔴 Block",
            ActionType.REJECT: "🚫 Reject"
        }
        return action_icons.get(self.action, f"❓ {self.action.value.title()}")
    
    @property
    def logging_display(self) -> str:
        """Get logging status with emoji for display."""
        return "🔍 Enabled" if self.log_enabled else "🔇 Disabled"
    
    @property
    def protocol_display(self) -> str:
        """Get protocol display name."""
        return self.protocol.display_name() if self.protocol else ""
    
    @property
    def direction_display(self) -> str:
        """Get direction display name."""
        return self.direction.value.title() if self.direction else ""
    
    @property
    def interface_display(self) -> str:
        """Get interface display name."""
        return self.interface if self.interface else "Any"
    
    def get_state_attributes(self) -> Dict[str, Any]:
        """Get Home Assistant state attributes dictionary.
        
        Returns:
            Dictionary of attributes for Home Assistant entity
        """
        attributes = {
            "rule_uuid": self.uuid,
            "action": self.action.value,
            "action_display": self.action_display,
            "sequence": self.sequence or "unknown",
            "logging": self.logging_display,
            "interface": self.interface_display
        }
        
        # Add network info if available
        if self.source_net:
            attributes["source"] = self.source_net
        if self.destination_net:
            attributes["destination"] = self.destination_net
        
        # Add protocol info if available
        if self.protocol:
            attributes["protocol"] = self.protocol_display
        
        # Add direction info if available
        if self.direction:
            attributes["direction"] = self.direction_display
        
        return attributes
    
    def __str__(self) -> str:
        """String representation of the rule."""
        return f"FirewallRule({self.uuid[:8]}: {self.display_name}, {self.action.value}, enabled={self.enabled})"
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return (f"FirewallRule(uuid='{self.uuid}', description='{self.description}', "
                f"enabled={self.enabled}, action={self.action.value})")


def parse_rules_dict(rules_data: Dict[str, Any]) -> Dict[str, FirewallRule]:
    """Parse a dictionary of rule data into FirewallRule objects.
    
    Args:
        rules_data: Dictionary mapping UUIDs to rule data
        
    Returns:
        Dictionary mapping UUIDs to FirewallRule objects
        
    Raises:
        ValueError: If rule data is invalid
    """
    if not isinstance(rules_data, dict):
        raise ValueError(f"Expected dict, got {type(rules_data)}")
    
    parsed_rules = {}
    invalid_rules = []
    
    for uuid, rule_data in rules_data.items():
        try:
            # Handle both direct rule data and nested formats
            if isinstance(rule_data, dict):
                # Ensure UUID is present
                if "uuid" not in rule_data:
                    rule_data = rule_data.copy()
                    rule_data["uuid"] = uuid
                    
                parsed_rules[uuid] = FirewallRule.from_dict(rule_data)
            else:
                # Handle non-dict rule data by creating minimal rule
                _LOGGER.warning("Rule %s has unexpected format (%s), creating minimal rule", 
                              uuid[:8], type(rule_data))
                minimal_rule_data = {
                    "uuid": uuid,
                    "description": f"Rule {uuid[:8]}",
                    "enabled": "0"
                }
                parsed_rules[uuid] = FirewallRule.from_dict(minimal_rule_data)
                
        except Exception as e:
            _LOGGER.error("Failed to parse rule %s: %s", uuid[:8], e)
            invalid_rules.append(uuid)
    
    if invalid_rules:
        _LOGGER.warning("Failed to parse %d rules: %s", 
                       len(invalid_rules), [uuid[:8] for uuid in invalid_rules])
    
    _LOGGER.debug("Successfully parsed %d/%d rules", 
                 len(parsed_rules), len(rules_data))
    
    return parsed_rules