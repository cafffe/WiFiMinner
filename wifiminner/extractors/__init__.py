"""
Platform-specific WiFi credential extractors.

This module provides extractors for:
- Windows (via netsh wlan commands)
- Linux (via NetworkManager configuration files)
- macOS (via security command / Keychain)
"""

from wifiminner.extractors.windows import WindowsExtractor
from wifiminner.extractors.linux import LinuxExtractor
from wifiminner.extractors.macos import MacOSExtractor

__all__ = [
    "WindowsExtractor",
    "LinuxExtractor",
    "MacOSExtractor",
]
