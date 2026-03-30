#!/usr/bin/env python3
"""
Update .env with LinkedIn Access Token

Safely updates the LINKEDIN_ACCESS_TOKEN in your .env file.
"""

import os
import sys


def update_env_token(token):
    """Update the LINKEDIN_ACCESS_TOKEN in .env file"""
    
    env_file = ".env"
    
    if not os.path.exists(env_file):
        print(f"Error: {env_file} not found")
        print("Please create a .env file first using: cp .env.example .env")
        return False
    
    # Read the current .env file
    with open(env_file, 'r') as f:
        lines = f.readlines()
    
    # Update or add the token
    updated = False
    new_lines = []
    
    for line in lines:
        if line.strip().startswith("LINKEDIN_ACCESS_TOKEN"):
            new_lines.append(f"LINKEDIN_ACCESS_TOKEN={token}\n")
            updated = True
        else:
            new_lines.append(line)
    
    # If token line wasn't found, add it
    if not updated:
        new_lines.append(f"LINKEDIN_ACCESS_TOKEN={token}\n")
    
    # Write back to .env
    with open(env_file, 'w') as f:
        f.writelines(new_lines)
    
    print(f"✓ Successfully updated {env_file}")
    print(f"✓ Token length: {len(token)} characters")
    
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 update_env.py <access_token>")
        print("\nExample:")
        print("python3 update_env.py 'AQXrs1aBc1dEfGhIjKlMnOpQrStUvWxYz...'")
        sys.exit(1)
    
    token = sys.argv[1].strip()
    
    if not token:
        print("Error: Token cannot be empty")
        sys.exit(1)
    
    if update_env_token(token):
        print("\nNext step: Test your server!")
        print("Run: uv run python server.py")
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
