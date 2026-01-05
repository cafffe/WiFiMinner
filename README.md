# WiFiMinner

A cross-platform WiFi credential extraction tool written in Python.

WiFiMinner extracts saved WiFi network credentials (SSIDs and passwords) from your local system. It supports Windows, Linux, and macOS.

## Disclaimer

**This tool is intended for personal use only.** Only use WiFiMinner on systems you own or have explicit permission to access. Unauthorized access to computer systems or networks is illegal.

The developers are not responsible for any misuse of this tool.

## Features

- Cross-platform support (Windows, Linux, macOS)
- Simple command-line interface
- No external dependencies (uses only Python standard library)
- Clean, readable output format

## Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/cafffe/WiFiMinner.git
cd WiFiMinner

# Install in development mode
pip install -e .
```

### Direct Usage

No installation required - run directly with Python:

```bash
python -m wifiminner
```

## Usage

### Basic Usage

```bash
# Run WiFiMinner
python -m wifiminner

# Or if installed via pip
wifiminner
```

### Command Line Options

```
usage: wifiminner [-h] [-v] [-q] [--no-disclaimer] [--platform-info]

Extract saved WiFi credentials from your system.

options:
  -h, --help       show this help message and exit
  -v, --version    show program's version number and exit
  -q, --quiet      Suppress banner and disclaimer
  --no-disclaimer  Skip the disclaimer message
  --platform-info  Show platform information and exit
```

### Example Output

```
==================================================
WiFi Credentials
==================================================

SSID: HomeNetwork
Password: MySecurePassword123
Security: WPA/WPA2-Personal
------------------------------
SSID: CoffeeShop_Guest
Password: guest2024
------------------------------
SSID: OfficeWiFi
Password: [Not stored]
------------------------------

Found 3 saved network(s)
```

## Platform-Specific Notes

### Windows

- Uses `netsh wlan` commands to extract credentials
- Most profiles are accessible without elevation
- Run as Administrator for access to all profiles

### Linux

- Reads NetworkManager configuration files from `/etc/NetworkManager/system-connections/`
- **Requires root/sudo access** to read system connection files
- Run with: `sudo python -m wifiminner`

### macOS

- Uses `security` command to access the Keychain
- Uses `networksetup` to list preferred networks
- May prompt for Keychain access when extracting passwords
- Running with `sudo` can bypass some prompts

## Project Structure

```
WiFiMinner/
├── wifiminner/
│   ├── __init__.py          # Package initialization
│   ├── __main__.py          # Module entry point
│   ├── main.py              # CLI and main logic
│   ├── detector.py          # Platform detection
│   ├── extractor.py         # Base extractor interface
│   ├── output.py            # Console output formatting
│   └── extractors/
│       ├── __init__.py
│       ├── windows.py       # Windows credential extraction
│       ├── linux.py         # Linux credential extraction
│       └── macos.py         # macOS credential extraction
├── setup.py                 # Package setup configuration
├── requirements.txt         # Dependencies (none required)
├── README.md               # This file
└── LICENSE                 # MIT License
```

## Requirements

- Python 3.8 or higher
- No external dependencies

### Platform Requirements

- **Windows**: Windows 7 or later with WiFi support
- **Linux**: NetworkManager (standard on most distributions)
- **macOS**: macOS 10.12 (Sierra) or later

## How It Works

### Windows
1. Lists all saved WiFi profiles using `netsh wlan show profiles`
2. For each profile, extracts the password using `netsh wlan show profile name="SSID" key=clear`

### Linux
1. Reads INI-format configuration files from NetworkManager's system-connections directory
2. Parses the `[wifi]` section for SSID and `[wifi-security]` section for the PSK

### macOS
1. Lists preferred networks using `networksetup -listpreferredwirelessnetworks`
2. For each network, retrieves the password from Keychain using `security find-generic-password`

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by similar WiFi credential recovery tools
- Built with cross-platform compatibility in mind
