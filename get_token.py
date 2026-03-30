#!/usr/bin/env python3
"""
LinkedIn OAuth Token Helper

This script helps you obtain a fresh LinkedIn access token through the OAuth flow.
"""

import http.server
import socketserver
import webbrowser
import urllib.request
import urllib.parse
import urllib.error
import json
from threading import Thread
import time

# LinkedIn OAuth Configuration
# Get these from your LinkedIn Developer Portal
CLIENT_ID = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_CLIENT_SECRET"  # Store this in .env or environment variables
REDIRECT_URI = "http://localhost:8000/callback"
AUTHORIZATION_URL = f"https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id={CLIENT_ID}&redirect_uri={urllib.parse.quote(REDIRECT_URI)}&scope=r_liteprofile"

auth_code = None
oauth_server = None


class OAuthCallbackHandler(http.server.SimpleHTTPRequestHandler):
    """Handles OAuth callback from LinkedIn"""

    def do_GET(self):
        global auth_code
        
        if self.path.startswith("/callback"):
            params = urllib.parse.urlparse(self.path)
            query = urllib.parse.parse_qs(params.query)
            
            if "code" in query:
                auth_code = query["code"][0]
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                success_html = """
                    <html>
                    <head><title>LinkedIn OAuth Success</title></head>
                    <body>
                    <h1>Authorization Successful!</h1>
                    <p>Your authorization code has been captured.</p>
                    <p>You can close this window and return to the terminal.</p>
                    </body>
                    </html>
                    """
                self.wfile.write(success_html.encode())
                print(f"\n[+] Authorization code received: {auth_code}")
            elif "error" in query:
                error = query["error"][0]
                self.send_response(400)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                error_html = f"<h1>Error: {error}</h1>"
                self.wfile.write(error_html.encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        """Suppress server logs"""
        pass


def start_oauth_server():
    """Start a simple OAuth callback server"""
    global oauth_server
    with socketserver.TCPServer(("", 8000), OAuthCallbackHandler) as httpd:
        oauth_server = httpd
        print("Starting OAuth callback server on http://localhost:8000")
        httpd.handle_request()  # Handle one request then close


def get_access_token(code):
    """Exchange authorization code for access token"""
    print(f"\nExchanging authorization code for access token...")
    
    data = urllib.parse.urlencode({
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI,
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET
    }).encode()
    
    req = urllib.request.Request(
        'https://www.linkedin.com/oauth/v2/accessToken',
        data=data
    )
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    
    try:
        response = urllib.request.urlopen(req)
        result = json.loads(response.read().decode())
        return result
    except urllib.error.HTTPError as e:
        error_response = e.read().decode()
        print(f"Error: {error_response}")
        return None


def main():
    print("=" * 60)
    print("LinkedIn OAuth Token Generator")
    print("=" * 60)
    
    # Start OAuth server in background
    server_thread = Thread(target=start_oauth_server, daemon=True)
    server_thread.start()
    
    # Give server time to start
    time.sleep(1)
    
    print(f"\nOpening browser to LinkedIn authorization page...")
    print(f"URL: {AUTHORIZATION_URL}")
    
    try:
        webbrowser.open(AUTHORIZATION_URL)
    except Exception as e:
        print(f"\nCould not open browser automatically.")
        print(f"Please visit this URL manually:\n{AUTHORIZATION_URL}")
    
    print("\nWaiting for authorization...")
    server_thread.join(timeout=60)
    
    if auth_code:
        print(f"\n✓ Got authorization code!")
        token_response = get_access_token(auth_code)
        
        if token_response:
            print("\n" + "=" * 60)
            print("SUCCESS! Here's your access token:")
            print("=" * 60)
            print(f"\nAccess Token: {token_response.get('access_token')}")
            print(f"Expires In: {token_response.get('expires_in')} seconds")
            print(f"Token Type: {token_response.get('token_type')}")
            
            print("\n" + "=" * 60)
            print("Next Steps:")
            print("=" * 60)
            print("\n1. Copy the access token above")
            print("2. Edit your .env file:")
            print("   nano .env")
            print("3. Update LINKEDIN_ACCESS_TOKEN with the token above")
            print("4. Save the file (Ctrl+X, then Y, then Enter)")
            print("\n5. Test the server:")
            print("   uv run python server.py")
            
            return token_response.get('access_token')
        else:
            print("\n✗ Failed to exchange code for token")
            return None
    else:
        print("\n✗ No authorization code received (timeout)")
        return None


if __name__ == "__main__":
    token = main()
