"""
Windows WiFi credential extractor.

Uses the 'netsh wlan' command to extract saved WiFi profiles
and their passwords from Windows systems.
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


class WindowsExtractor(BaseExtractor):
    """
    Extracts WiFi credentials from Windows systems using netsh wlan commands.

    This extractor works by:
    1. Listing all saved WiFi profiles via 'netsh wlan show profiles'
    2. For each profile, extracting the password via 'netsh wlan show profile name=X key=clear'
    """

    def __init__(self):
        """Initialize the Windows extractor."""
        self._encoding = "utf-8"
        # Try cp437 (DOS) encoding as fallback for some Windows locales
        self._fallback_encoding = "cp437"

    def check_privileges(self) -> bool:
        """
        Check if netsh wlan commands are available.

        On Windows, most users can view their own saved WiFi profiles.
        Some restricted environments may block netsh access.

        Returns:
            bool: True if netsh wlan is accessible
        """
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "profiles"],
                capture_output=True,
                timeout=10,
            )
            return result.returncode == 0
        except (subprocess.SubprocessError, FileNotFoundError, OSError):
            return False

    def extract_all(self) -> List[WiFiCredential]:
        """
        Extract all saved WiFi credentials from Windows.

        Returns:
            List[WiFiCredential]: List of extracted credentials

        Raises:
            ExtractionError: If extraction fails
            PrivilegeError: If netsh is not accessible
        """
        if not self.check_privileges():
            raise PrivilegeError(
                "Unable to access netsh wlan. "
                "Make sure you're running on Windows with WiFi support."
            )

        profiles = self._get_profiles()
        credentials = []

        for ssid in profiles:
            try:
                password, security_type = self._get_profile_details(ssid)
                credentials.append(
                    WiFiCredential(
                        ssid=ssid,
                        password=password,
                        security_type=security_type,
                    )
                )
            except ExtractionError:
                # If we can't get details for a specific profile, still include it
                credentials.append(WiFiCredential(ssid=ssid))

        return credentials

    def _run_netsh_command(self, args: List[str]) -> str:
        """
        Run a netsh command and return the output.

        Args:
            args: Arguments to pass to netsh

        Returns:
            str: Command output

        Raises:
            ExtractionError: If command fails
        """
        try:
            result = subprocess.run(
                ["netsh"] + args,
                capture_output=True,
                timeout=30,
            )

            # Try primary encoding first
            try:
                output = result.stdout.decode(self._encoding)
            except UnicodeDecodeError:
                output = result.stdout.decode(self._fallback_encoding, errors="replace")

            if result.returncode != 0:
                raise ExtractionError(f"netsh command failed: {' '.join(args)}")

            return output

        except subprocess.TimeoutExpired:
            raise ExtractionError("netsh command timed out")
        except FileNotFoundError:
            raise ExtractionError("netsh command not found")

    def _get_profiles(self) -> List[str]:
        """
        Get list of all saved WiFi profile names.

        Returns:
            List[str]: List of SSID names
        """
        output = self._run_netsh_command(["wlan", "show", "profiles"])

        # Parse profile names from output
        # Line format: "    All User Profile     : NetworkName"
        profiles = []
        pattern = r"All User Profile\s*:\s*(.+)"

        for line in output.split("\n"):
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                ssid = match.group(1).strip()
                if ssid:
                    profiles.append(ssid)

        return profiles

    def _get_profile_details(self, ssid: str) -> tuple[Optional[str], Optional[str]]:
        """
        Get password and security type for a specific profile.

        Args:
            ssid: The network SSID to query

        Returns:
            tuple: (password, security_type) - either may be None
        """
        try:
            output = self._run_netsh_command(
                ["wlan", "show", "profile", f"name={ssid}", "key=clear"]
            )
        except ExtractionError:
            return None, None

        password = self._parse_key_content(output)
        security_type = self._parse_security_type(output)

        return password, security_type

    def _parse_key_content(self, output: str) -> Optional[str]:
        """
        Parse the password from netsh output.

        Args:
            output: The netsh command output

        Returns:
            Optional[str]: The password if found, None otherwise
        """
        # Pattern matches "Key Content            : password"
        pattern = r"Key Content\s*:\s*(.+)"

        for line in output.split("\n"):
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                password = match.group(1).strip()
                if password:
                    return password

        return None

    def _parse_security_type(self, output: str) -> Optional[str]:
        """
        Parse the security type from netsh output.

        Args:
            output: The netsh command output

        Returns:
            Optional[str]: The security type if found, None otherwise
        """
        # Pattern matches "Authentication         : WPA2-Personal"
        pattern = r"Authentication\s*:\s*(.+)"

        for line in output.split("\n"):
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                security = match.group(1).strip()
                if security:
                    return security

        return None
