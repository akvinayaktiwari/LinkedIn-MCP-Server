#!/usr/bin/env python3
"""
LinkedIn OAuth 2.0 Handler
Automatically handles the OAuth callback and exchanges auth code for access token
"""

import os
import sys
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

CLIENT_ID = "860wag4c0zsfjc"
CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET", "").strip()  # Add this to .env
REDIRECT_URI = "http://localhost:8000/callback"
SCOPES = "openid profile email"

class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Handle the OAuth callback"""
        # Parse the query parameters
        parsed_path = urlparse(self.path)
        params = parse_qs(parsed_path.query)
        
        if "error" in params:
            self.send_response(400)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            error = params["error"][0]
            error_desc = params.get("error_description", [""])[0]
            self.wfile.write(f"<h1>Authorization Error</h1><p>{error}: {error_desc}</p>".encode())
            return
        
        auth_code = params.get("code", [None])[0]
        
        if not auth_code:
            self.send_response(400)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h1>Error: No authorization code received</h1>")
            return
        
        # Exchange code for access token
        try:
            response = httpx.post(
                "https://www.linkedin.com/oauth/v2/accessToken",
                data={
                    "grant_type": "authorization_code",
                    "code": auth_code,
                    "redirect_uri": REDIRECT_URI,
                    "client_id": CLIENT_ID,
                    "client_secret": CLIENT_SECRET,
                },
            )
            
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data.get("access_token")
                
                # Save to .env file
                env_path = os.path.join(os.path.dirname(__file__), ".env")
                with open(env_path, "r") as f:
                    env_content = f.read()
                
                # Replace or add the token
                if "LINKEDIN_ACCESS_TOKEN=" in env_content:
                    env_content = env_content.replace(
                        "LINKEDIN_ACCESS_TOKEN=your_token_here",
                        f"LINKEDIN_ACCESS_TOKEN={access_token}"
                    )
                else:
                    env_content += f"\nLINKEDIN_ACCESS_TOKEN={access_token}\n"
                
                with open(env_path, "w") as f:
                    f.write(env_content)
                
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(b"""
                <h1>Success!</h1>
                <p>Access token obtained and saved to .env file</p>
                <p>Token: <code>""" + access_token[:20].encode() + b"""...</code></p>
                <p>You can close this window.</p>
                """)
                
                # Stop the server
                CallbackHandler.server.shutdown()
                
            else:
                self.send_response(response.status_code)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                error_text = response.text
                self.wfile.write(f"<h1>Token Exchange Failed</h1><p>{error_text}</p>".encode())
                
        except Exception as e:
            self.send_response(500)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(f"<h1>Error: {str(e)}</h1>".encode())
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass

def main():
    """Start the OAuth handler"""
    if not CLIENT_SECRET:
        print("ERROR: LINKEDIN_CLIENT_SECRET not set in .env")
        print("Add this line to your .env file:")
        print("LINKEDIN_CLIENT_SECRET=your_client_secret_here")
        sys.exit(1)
    
    # Start server
    server = HTTPServer(("localhost", 8000), CallbackHandler)
    CallbackHandler.server = server
    
    # Open browser
    auth_url = f"https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&scope={SCOPES}"
    print(f"Opening browser to authorize...")
    webbrowser.open(auth_url)
    
    print("Waiting for callback on http://localhost:8000/callback...")
    
    try:
        server.handle_request()
        print("OAuth flow completed successfully!")
    except KeyboardInterrupt:
        print("\nOAuth handler stopped")

if __name__ == "__main__":
    main()
