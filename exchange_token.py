#!/usr/bin/env python3
"""
LinkedIn Access Token Exchange

Simple script to exchange an authorization code for an access token.
Usage: python3 exchange_token.py <authorization_code>
Or enter the code when prompted.
"""

import sys
import urllib.request
import urllib.parse
import urllib.error
import json

# LinkedIn OAuth Configuration
# Get these from your LinkedIn Developer Portal
CLIENT_ID = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_CLIENT_SECRET"  # Store this in .env or environment variables
REDIRECT_URI = "http://localhost:8000/callback"


def exchange_code_for_token(auth_code):
    """Exchange authorization code for access token"""
    print("\n" + "=" * 60)
    print("Exchanging authorization code for access token...")
    print("=" * 60)
    
    data = urllib.parse.urlencode({
        'grant_type': 'authorization_code',
        'code': auth_code,
        'redirect_uri': REDIRECT_URI,
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET
    }).encode()
    
    req = urllib.request.Request(
        'https://www.linkedin.com/oauth/v2/accessToken',
        data=data,
        method='POST'
    )
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    
    try:
        response = urllib.request.urlopen(req)
        result = json.loads(response.read().decode())
        
        access_token = result.get('access_token')
        expires_in = result.get('expires_in')
        
        if access_token:
            print("\n" + "=" * 60)
            print("SUCCESS! Access Token Obtained")
            print("=" * 60)
            print(f"\nAccess Token:\n{access_token}\n")
            print(f"Expires In: {expires_in} seconds")
            print(f"Token Type: {result.get('token_type')}")
            
            print("\n" + "=" * 60)
            print("Next Steps:")
            print("=" * 60)
            print("\n1. Copy the access token above (select and Cmd+C)")
            print("2. Edit your .env file:")
            print("   nano .env")
            print("3. Update LINKEDIN_ACCESS_TOKEN with the token")
            print("4. Save the file (Ctrl+X, Y, Enter)")
            print("5. Test with: uv run python server.py")
            
            return access_token
        else:
            print(f"Error: {result}")
            return None
            
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"\nHTTP Error {e.code}:")
        print(error_body)
        
        try:
            error_json = json.loads(error_body)
            if error_json.get('error') == 'invalid_grant':
                print("\n⚠️  Error: Invalid grant (code expired or already used)")
                print("You need to get a fresh authorization code.")
        except:
            pass
        
        return None
    except Exception as e:
        print(f"Error: {str(e)}")
        return None


def main():
    print("\n" + "=" * 60)
    print("LinkedIn Access Token Exchange")
    print("=" * 60)
    
    # Get auth code from command line or prompt
    if len(sys.argv) > 1:
        auth_code = sys.argv[1]
    else:
        print("\nPaste your LinkedIn authorization code below:")
        print("(The code from the redirect URL after authorizing)\n")
        auth_code = input("Authorization Code: ").strip()
    
    if not auth_code:
        print("Error: No authorization code provided")
        sys.exit(1)
    
    token = exchange_code_for_token(auth_code)
    
    if token:
        print("\n[+] Token obtained successfully!")
        return 0
    else:
        print("\n[-] Failed to obtain token")
        return 1


if __name__ == "__main__":
    sys.exit(main())
