from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, Any

if False:  # TYPE_CHECKING
    from .models import FirewallRule

class FirewallInterface(ABC):
    """Abstract interface for firewall operations.
    
    This interface defines the contract for firewall API implementations,
    allowing for better testability and future extensibility to support
    different firewall vendors.
    """

    @abstractmethod
    async def async_get_rules(self) -> Dict[str, FirewallRule]:
        """Get all firewall rules.
        
        Returns:
            Dict mapping rule UUIDs to FirewallRule objects.
            
        Raises:
            Exception: If the API call fails.
        """
        pass

    @abstractmethod
    async def async_set_rule_state(self, uuid: str, enable: bool) -> None:
        """Enable or disable a specific firewall rule.
        
        Args:
            uuid: The unique identifier of the rule.
            enable: True to enable the rule, False to disable.
            
        Raises:
            Exception: If the API call fails.
        """
        pass

    @abstractmethod
    async def async_get_rule(self, uuid: str) -> FirewallRule:
        """Get the status and details of a specific rule.
        
        Args:
            uuid: The unique identifier of the rule.
            
        Returns:
            FirewallRule object containing rule status and details.
            
        Raises:
            Exception: If the API call fails.
        """
        pass

    @abstractmethod
    async def async_close(self) -> None:
        """Clean up resources and close connections.
        
        This method should be called when the API client is no longer needed.
        """
        pass