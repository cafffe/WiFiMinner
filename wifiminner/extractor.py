"""
Base extractor interface and data classes for WiFiMinner.

Defines the WiFiCredential data class and the abstract BaseExtractor
interface that all platform-specific extractors must implement.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class WiFiCredential:
    """
    Represents a WiFi network credential.

    Attributes:
        ssid: The network name (SSID)
        password: The network password (None if not stored/accessible)
        security_type: The security type (WPA2, WPA3, WEP, Open, etc.)
    """

    ssid: str
    password: Optional[str] = None
    security_type: Optional[str] = None

    def __str__(self) -> str:
        """Return a string representation of the credential."""
        pwd_display = self.password if self.password else "[Not stored]"
        return f"SSID: {self.ssid}, Password: {pwd_display}"

    def has_password(self) -> bool:
        """Check if a password is available for this network."""
        return self.password is not None and len(self.password) > 0


class ExtractionError(Exception):
    """Raised when credential extraction fails."""

    pass


class PrivilegeError(Exception):
    """Raised when insufficient privileges to extract credentials."""

    pass


class BaseExtractor(ABC):
    """
    Abstract base class for platform-specific WiFi credential extractors.

    All platform extractors must implement extract_all() and check_privileges().
    """

    @abstractmethod
    def extract_all(self) -> List[WiFiCredential]:
        """
        Extract all saved WiFi credentials from the system.

        Returns:
            List[WiFiCredential]: List of extracted credentials

        Raises:
            ExtractionError: If extraction fails
            PrivilegeError: If insufficient privileges
        """
        pass

    @abstractmethod
    def check_privileges(self) -> bool:
        """
        Check if the current user has sufficient privileges to extract credentials.

        Returns:
            bool: True if privileges are sufficient, False otherwise
        """
        pass

    def get_ssid_list(self) -> List[str]:
        """
        Get a list of saved network SSIDs without passwords.

        Returns:
            List[str]: List of SSID names
        """
        credentials = self.extract_all()
        return [cred.ssid for cred in credentials]
