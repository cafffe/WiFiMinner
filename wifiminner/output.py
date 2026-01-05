"""
Console output formatting for WiFiMinner.

Provides functions to display WiFi credentials in a clean,
readable format on the console.
"""

from typing import List

from wifiminner.extractor import WiFiCredential


def display_credentials(credentials: List[WiFiCredential]) -> None:
    """
    Display WiFi credentials in a formatted console output.

    Args:
        credentials: List of WiFiCredential objects to display
    """
    print()
    print("=" * 50)
    print("WiFi Credentials")
    print("=" * 50)
    print()

    if not credentials:
        print("No saved WiFi networks found.")
        print()
        return

    for cred in credentials:
        print(f"SSID: {cred.ssid}")
        password_display = cred.password if cred.password else "[Not stored]"
        print(f"Password: {password_display}")
        if cred.security_type:
            print(f"Security: {cred.security_type}")
        print("-" * 30)

    print()
    print(f"Found {len(credentials)} saved network(s)")
    print()


def display_error(message: str) -> None:
    """
    Display an error message.

    Args:
        message: The error message to display
    """
    print()
    print("ERROR: " + message)
    print()


def display_warning(message: str) -> None:
    """
    Display a warning message.

    Args:
        message: The warning message to display
    """
    print()
    print("WARNING: " + message)
    print()


def display_info(message: str) -> None:
    """
    Display an informational message.

    Args:
        message: The info message to display
    """
    print(message)


def display_banner() -> None:
    """Display the WiFiMinner banner."""
    print()
    print("=" * 50)
    print("  WiFiMinner - WiFi Credential Extractor")
    print("=" * 50)
    print()


def display_disclaimer() -> None:
    """Display the usage disclaimer."""
    print("DISCLAIMER: This tool is for personal use only.")
    print("Only use on systems you own or have explicit")
    print("permission to access.")
    print()
