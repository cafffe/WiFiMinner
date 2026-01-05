#!/usr/bin/env python3
"""
WiFiMinner - Cross-platform WiFi credential extraction tool.

Main entry point and CLI interface.

Usage:
    python -m wifiminner
    wifiminner  (if installed via pip)

DISCLAIMER: This tool is for personal use only.
Only use on systems you own or have explicit permission to access.
"""

import sys
import argparse

from wifiminner.detector import detect_platform, UnsupportedPlatformError, get_platform_info
from wifiminner.extractor import ExtractionError, PrivilegeError
from wifiminner.output import (
    display_credentials,
    display_error,
    display_warning,
    display_banner,
    display_disclaimer,
    display_info,
)
from wifiminner.extractors.windows import WindowsExtractor
from wifiminner.extractors.linux import LinuxExtractor
from wifiminner.extractors.macos import MacOSExtractor


def get_extractor(platform: str):
    """
    Get the appropriate extractor for the current platform.

    Args:
        platform: The platform identifier ('windows', 'linux', 'darwin')

    Returns:
        BaseExtractor: The platform-specific extractor instance
    """
    extractors = {
        "windows": WindowsExtractor,
        "linux": LinuxExtractor,
        "darwin": MacOSExtractor,
    }

    extractor_class = extractors.get(platform)
    if extractor_class is None:
        raise UnsupportedPlatformError(f"No extractor available for: {platform}")

    return extractor_class()


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        prog="wifiminner",
        description="Extract saved WiFi credentials from your system.",
        epilog="DISCLAIMER: Only use on systems you own or have permission to access.",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )

    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress banner and disclaimer",
    )

    parser.add_argument(
        "--no-disclaimer",
        action="store_true",
        help="Skip the disclaimer message",
    )

    parser.add_argument(
        "--platform-info",
        action="store_true",
        help="Show platform information and exit",
    )

    return parser.parse_args()


def show_platform_info():
    """Display platform information."""
    info = get_platform_info()
    print()
    print("Platform Information:")
    print("-" * 30)
    print(f"System: {info['system']}")
    print(f"Release: {info['release']}")
    print(f"Version: {info['version']}")
    print(f"Machine: {info['machine']}")
    print(f"Python: {info['python_version']}")
    print()


def main():
    """Main entry point for WiFiMinner."""
    args = parse_args()

    # Handle platform info request
    if args.platform_info:
        show_platform_info()
        return 0

    # Display banner and disclaimer
    if not args.quiet:
        display_banner()
        if not args.no_disclaimer:
            display_disclaimer()

    # Detect platform
    try:
        platform = detect_platform()
        if not args.quiet:
            display_info(f"Detected platform: {platform}")
    except UnsupportedPlatformError as e:
        display_error(str(e))
        return 1

    # Get appropriate extractor
    try:
        extractor = get_extractor(platform)
    except UnsupportedPlatformError as e:
        display_error(str(e))
        return 1

    # Check privileges
    if not extractor.check_privileges():
        if platform == "linux":
            display_warning(
                "Insufficient privileges to read WiFi credentials.\n"
                "Try running with: sudo python -m wifiminner"
            )
        elif platform == "darwin":
            display_warning(
                "May need elevated privileges or Keychain access.\n"
                "You might be prompted to enter your password."
            )
        else:
            display_warning(
                "Some credentials may not be accessible.\n"
                "Try running as Administrator for full access."
            )

    # Extract credentials
    try:
        credentials = extractor.extract_all()
        display_credentials(credentials)
        return 0

    except PrivilegeError as e:
        display_error(str(e))
        if platform == "linux":
            display_info("Hint: Run with sudo for full access to WiFi credentials.")
        return 1

    except ExtractionError as e:
        display_error(f"Extraction failed: {e}")
        return 1

    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        return 130

    except Exception as e:
        display_error(f"Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
