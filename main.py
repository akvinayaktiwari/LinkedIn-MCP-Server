"""
LinkedIn MCP Server Entry Point

This is a wrapper around server.py for convenience.
"""

import subprocess
import sys

if __name__ == "__main__":
    subprocess.run([sys.executable, "server.py"], cwd=".")
