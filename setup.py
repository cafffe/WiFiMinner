"""Setup configuration for WiFiMinner."""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="wifiminner",
    version="1.0.0",
    author="WiFiMinner Contributors",
    description="Cross-platform WiFi credential extraction tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/cafffe/WiFiMinner",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Security",
        "Topic :: System :: Networking",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "wifiminner=wifiminner.main:main",
        ],
    },
)
