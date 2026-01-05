"""
Linux WiFi credential extractor.

Extracts saved WiFi credentials from NetworkManager configuration files
located in /etc/NetworkManager/system-connections/.
"""

import os
import configparser
from pathlib import Path
from typing import List, Optional

from wifiminner.extractor import (
    BaseExtractor,
    WiFiCredential,
    ExtractionError,
    PrivilegeError,
)


class LinuxExtractor(BaseExtractor):
    """
    Extracts WiFi credentials from Linux systems using NetworkManager config files.

    NetworkManager stores WiFi profiles as INI-format files in:
    - /etc/NetworkManager/system-connections/ (system-wide, requires root)
    - ~/.local/share/networkmanager/ (user connections, if exists)

    The files contain sections like:
    [wifi]
    ssid=NetworkName

    [wifi-security]
    key-mgmt=wpa-psk
    psk=password123
    """

    # Primary path for NetworkManager connections (requires root)
    SYSTEM_CONNECTIONS_PATH = "/etc/NetworkManager/system-connections"

    # Alternative user-level path
    USER_CONNECTIONS_PATH = os.path.expanduser(
        "~/.local/share/networkmanager/connections"
    )

    def __init__(self):
        """Initialize the Linux extractor."""
        self._connection_paths = [
            self.SYSTEM_CONNECTIONS_PATH,
            self.USER_CONNECTIONS_PATH,
        ]

    def check_privileges(self) -> bool:
        """
        Check if we have read access to NetworkManager connection files.

        Returns:
            bool: True if at least one connections directory is accessible
        """
        for path in self._connection_paths:
            if os.path.isdir(path) and os.access(path, os.R_OK):
                # Check if we can actually read files in the directory
                try:
                    files = os.listdir(path)
                    # Try to read at least one file
                    for f in files:
                        filepath = os.path.join(path, f)
                        if os.path.isfile(filepath) and os.access(filepath, os.R_OK):
                            return True
                except (OSError, PermissionError):
                    continue

        return False

    def extract_all(self) -> List[WiFiCredential]:
        """
        Extract all saved WiFi credentials from NetworkManager.

        Returns:
            List[WiFiCredential]: List of extracted credentials

        Raises:
            ExtractionError: If extraction fails
            PrivilegeError: If no readable connection files found
        """
        credentials = []
        files_found = False

        for conn_path in self._connection_paths:
            if not os.path.isdir(conn_path):
                continue

            try:
                files = os.listdir(conn_path)
                files_found = True
            except (OSError, PermissionError):
                continue

            for filename in files:
                filepath = os.path.join(conn_path, filename)

                if not os.path.isfile(filepath):
                    continue

                try:
                    cred = self._parse_connection_file(filepath)
                    if cred:
                        credentials.append(cred)
                except (PermissionError, OSError):
                    # Skip files we can't read
                    continue

        if not files_found:
            raise PrivilegeError(
                "Cannot access NetworkManager connection files. "
                "Try running with sudo/root privileges."
            )

        return credentials

    def _parse_connection_file(self, filepath: str) -> Optional[WiFiCredential]:
        """
        Parse a NetworkManager connection file.

        Args:
            filepath: Path to the connection file

        Returns:
            Optional[WiFiCredential]: Extracted credential, or None if not a WiFi connection
        """
        config = configparser.ConfigParser()

        try:
            # NetworkManager files may have special characters, read with permissive mode
            config.read(filepath, encoding="utf-8")
        except (configparser.Error, UnicodeDecodeError):
            # Try with latin-1 as fallback
            try:
                config.read(filepath, encoding="latin-1")
            except configparser.Error:
                return None

        # Check if this is a WiFi connection
        if not config.has_section("wifi"):
            return None

        # Get connection type from [connection] section
        if config.has_section("connection"):
            conn_type = config.get("connection", "type", fallback="")
            if conn_type != "wifi" and conn_type != "802-11-wireless":
                return None

        # Extract SSID
        ssid = self._get_ssid(config)
        if not ssid:
            return None

        # Extract password and security type
        password = self._get_password(config)
        security_type = self._get_security_type(config)

        return WiFiCredential(
            ssid=ssid,
            password=password,
            security_type=security_type,
        )

    def _get_ssid(self, config: configparser.ConfigParser) -> Optional[str]:
        """
        Extract SSID from config.

        Args:
            config: Parsed config file

        Returns:
            Optional[str]: The SSID if found
        """
        if not config.has_section("wifi"):
            return None

        # SSID can be stored as plain text or as bytes
        ssid = config.get("wifi", "ssid", fallback=None)

        if ssid:
            # Remove quotes if present
            ssid = ssid.strip("'\"")

            # Handle byte-encoded SSIDs (format: 0x48656c6c6f)
            if ssid.startswith("0x"):
                try:
                    ssid = bytes.fromhex(ssid[2:]).decode("utf-8")
                except (ValueError, UnicodeDecodeError):
                    pass

        return ssid

    def _get_password(self, config: configparser.ConfigParser) -> Optional[str]:
        """
        Extract password from config.

        Args:
            config: Parsed config file

        Returns:
            Optional[str]: The password if found
        """
        if not config.has_section("wifi-security"):
            return None

        # PSK (Pre-Shared Key) is the password for WPA/WPA2
        password = config.get("wifi-security", "psk", fallback=None)

        if password:
            # Remove quotes if present
            password = password.strip("'\"")

        # Also check for WEP keys
        if not password:
            for i in range(4):
                wep_key = config.get("wifi-security", f"wep-key{i}", fallback=None)
                if wep_key:
                    password = wep_key.strip("'\"")
                    break

        return password

    def _get_security_type(self, config: configparser.ConfigParser) -> Optional[str]:
        """
        Extract security type from config.

        Args:
            config: Parsed config file

        Returns:
            Optional[str]: The security type if found
        """
        if not config.has_section("wifi-security"):
            return "Open"

        key_mgmt = config.get("wifi-security", "key-mgmt", fallback=None)

        if key_mgmt:
            # Map key-mgmt values to friendly names
            security_map = {
                "wpa-psk": "WPA/WPA2-Personal",
                "wpa-eap": "WPA/WPA2-Enterprise",
                "sae": "WPA3-Personal",
                "wpa-eap-suite-b-192": "WPA3-Enterprise",
                "ieee8021x": "802.1X",
                "none": "Open",
                "wep": "WEP",
            }
            return security_map.get(key_mgmt, key_mgmt.upper())

        return None
