"""
WiFiMinner - Cross-platform WiFi credential extraction tool.

This tool extracts saved WiFi credentials from the local system.
Supports Windows, Linux, and macOS.

DISCLAIMER: This tool is intended for personal use only.
Only use on systems you own or have explicit permission to access.
"""

__version__ = "1.0.0"
__author__ = "WiFiMinner Contributors"

from wifiminner.extractor import WiFiCredential, BaseExtractor
from wifiminner.detector import detect_platform, UnsupportedPlatformError

__all__ = [
    "WiFiCredential",
    "BaseExtractor",
    "detect_platform",
    "UnsupportedPlatformError",
]
