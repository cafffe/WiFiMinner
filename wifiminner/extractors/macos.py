"""
macOS WiFi credential extractor.

Uses the 'security' command to access the macOS Keychain and extract
saved WiFi passwords. Also uses 'networksetup' to list preferred networks.
"""

import subprocess
import re
from typing import List, Optional

from wifiminner.extractor import (
    BaseExtractor,
    WiFiCredential,
    ExtractionError,
    PrivilegeError,
)


class MacOSExtractor(BaseExtractor):
    """
    Extracts WiFi credentials from macOS systems using Keychain access.

    This extractor works by:
    1. Listing preferred wireless networks via 'networksetup -listpreferredwirelessnetworks'
    2. For each network, extracting the password via 'security find-generic-password'

    Note: The user may be prompted to allow Keychain access when extracting passwords.
    Running with sudo can bypass some prompts.
    """

    # Default WiFi interface on macOS
    DEFAULT_INTERFACE = "en0"

    def __init__(self, interface: Optional[str] = None):
        """
        Initialize the macOS extractor.

        Args:
            interface: WiFi interface name (default: en0)
        """
        self._interface = interface or self.DEFAULT_INTERFACE

    def check_privileges(self) -> bool:
        """
        Check if networksetup and security commands are available.

        Returns:
            bool: True if commands are accessible
        """
        try:
            # Check networksetup
            result = subprocess.run(
                ["networksetup", "-listallhardwareports"],
                capture_output=True,
                timeout=10,
            )
            if result.returncode != 0:
                return False

            # Check security command exists
            result = subprocess.run(
                ["which", "security"],
                capture_output=True,
                timeout=5,
            )
            return result.returncode == 0

        except (subprocess.SubprocessError, FileNotFoundError, OSError):
            return False

    def extract_all(self) -> List[WiFiCredential]:
        """
        Extract all saved WiFi credentials from macOS Keychain.

        Returns:
            List[WiFiCredential]: List of extracted credentials

        Raises:
            ExtractionError: If extraction fails
            PrivilegeError: If commands are not accessible
        """
        if not self.check_privileges():
            raise PrivilegeError(
                "Unable to access macOS network commands. "
                "Make sure you're running on macOS."
            )

        # Get list of preferred networks
        networks = self._get_preferred_networks()
        credentials = []

        for ssid in networks:
            try:
                password = self._get_password_from_keychain(ssid)
                credentials.append(
                    WiFiCredential(
                        ssid=ssid,
                        password=password,
                        security_type=None,  # Not easily available on macOS
                    )
                )
            except ExtractionError:
                # Include network even if we can't get password
                credentials.append(WiFiCredential(ssid=ssid))

        return credentials

    def _get_preferred_networks(self) -> List[str]:
        """
        Get list of preferred wireless networks.

        Returns:
            List[str]: List of SSID names
        """
        try:
            result = subprocess.run(
                ["networksetup", "-listpreferredwirelessnetworks", self._interface],
                capture_output=True,
                timeout=15,
                text=True,
            )

            if result.returncode != 0:
                # Try to find the correct WiFi interface
                wifi_interface = self._find_wifi_interface()
                if wifi_interface and wifi_interface != self._interface:
                    result = subprocess.run(
                        ["networksetup", "-listpreferredwirelessnetworks", wifi_interface],
                        capture_output=True,
                        timeout=15,
                        text=True,
                    )

            if result.returncode != 0:
                return []

            return self._parse_network_list(result.stdout)

        except subprocess.TimeoutExpired:
            raise ExtractionError("networksetup command timed out")
        except FileNotFoundError:
            raise ExtractionError("networksetup command not found")

    def _find_wifi_interface(self) -> Optional[str]:
        """
        Find the WiFi hardware interface name.

        Returns:
            Optional[str]: The WiFi interface name (e.g., en0, en1)
        """
        try:
            result = subprocess.run(
                ["networksetup", "-listallhardwareports"],
                capture_output=True,
                timeout=10,
                text=True,
            )

            if result.returncode != 0:
                return None

            # Parse output to find Wi-Fi interface
            # Format:
            # Hardware Port: Wi-Fi
            # Device: en0
            lines = result.stdout.split("\n")
            found_wifi = False

            for line in lines:
                if "Wi-Fi" in line or "AirPort" in line:
                    found_wifi = True
                elif found_wifi and line.startswith("Device:"):
                    match = re.search(r"Device:\s*(\w+)", line)
                    if match:
                        return match.group(1)
                    found_wifi = False

            return None

        except (subprocess.SubprocessError, OSError):
            return None

    def _parse_network_list(self, output: str) -> List[str]:
        """
        Parse the output of networksetup -listpreferredwirelessnetworks.

        Args:
            output: Command output

        Returns:
            List[str]: List of network names
        """
        networks = []
        lines = output.strip().split("\n")

        # Skip the header line ("Preferred networks on en0:")
        for line in lines[1:]:
            ssid = line.strip()
            if ssid:
                networks.append(ssid)

        return networks

    def _get_password_from_keychain(self, ssid: str) -> Optional[str]:
        """
        Get password for a network from the Keychain.

        Args:
            ssid: The network SSID

        Returns:
            Optional[str]: The password if found and accessible
        """
        try:
            # The password is output to stderr in the format:
            # password: "actualpassword"
            result = subprocess.run(
                [
                    "security",
                    "find-generic-password",
                    "-ga",
                    ssid,
                    "-w",  # Output only the password
                ],
                capture_output=True,
                timeout=30,
                text=True,
            )

            # If -w works, password is in stdout
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()

            # Fallback: try without -w and parse stderr
            result = subprocess.run(
                [
                    "security",
                    "find-generic-password",
                    "-ga",
                    ssid,
                ],
                capture_output=True,
                timeout=30,
                text=True,
            )

            if result.returncode == 0:
                return self._parse_security_output(result.stderr)

            return None

        except subprocess.TimeoutExpired:
            return None
        except (FileNotFoundError, OSError):
            return None

    def _parse_security_output(self, stderr: str) -> Optional[str]:
        """
        Parse password from security command stderr output.

        The output format is:
        password: "theactualpassword"

        Args:
            stderr: The stderr output from security command

        Returns:
            Optional[str]: The password if found
        """
        # Match password: "value" or password: 0x... (hex encoded)
        pattern = r'password:\s*(?:"([^"]+)"|(\S+))'

        match = re.search(pattern, stderr)
        if match:
            # Return the quoted password or the hex value
            password = match.group(1) or match.group(2)

            # Handle hex-encoded passwords
            if password and password.startswith("0x"):
                try:
                    password = bytes.fromhex(password[2:]).decode("utf-8")
                except (ValueError, UnicodeDecodeError):
                    pass

            return password

        return None
