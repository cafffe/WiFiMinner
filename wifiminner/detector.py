"""
Platform detection module for WiFiMinner.

Detects the current operating system and returns the appropriate
platform identifier for selecting the correct extractor.
"""

import platform


class UnsupportedPlatformError(Exception):
    """Raised when running on an unsupported platform."""

    pass


def detect_platform() -> str:
    """
    Detect the current operating system platform.

    Returns:
        str: One of 'windows', 'linux', or 'darwin' (macOS)

    Raises:
        UnsupportedPlatformError: If the platform is not supported
    """
    system = platform.system().lower()

    supported_platforms = {
        "windows": "windows",
        "linux": "linux",
        "darwin": "darwin",
    }

    if system in supported_platforms:
        return supported_platforms[system]

    raise UnsupportedPlatformError(
        f"Unsupported platform: {system}. "
        f"WiFiMinner supports: Windows, Linux, and macOS."
    )


def get_platform_info() -> dict:
    """
    Get detailed information about the current platform.

    Returns:
        dict: Platform information including system, release, and version
    """
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
    }
