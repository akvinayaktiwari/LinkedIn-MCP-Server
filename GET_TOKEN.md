# Getting Your LinkedIn Access Token

## Overview

Your LinkedIn MCP server requires a valid access token to make API calls. This guide walks you through obtaining one using LinkedIn's OAuth 2.0 flow.

## Prerequisites

- LinkedIn Developer account (https://www.linkedin.com/developers/)
- The app credentials (Client ID & Client Secret) already configured
- This project's helper scripts

## Step-by-Step Instructions

### Option 1: Automatic Browser-Based OAuth (Easiest)

This method opens your browser, guides you through LinkedIn authorization, and automatically captures the token.

```bash
cd /Users/akvinayaktiwari/MCPServers/linkedin-mcp-server
uv run python get_token.py
```

The script will:
1. Start a local OAuth callback server
2. Open your browser to LinkedIn authorization page
3. Ask you to authorize the app
4. Capture the authorization code
5. Exchange it for an access token
6. Display the token for you to copy

**Then update your .env file:**
```bash
# Edit .env
nano .env

# Paste the token:
LINKEDIN_ACCESS_TOKEN=<your_token_here>

# Save: Ctrl+X, Y, Enter
```

---

### Option 2: Manual OAuth Flow (If browser method fails)

If the automatic method doesn't work, follow these manual steps:

#### Step 1: Get the Authorization URL

The authorization URL is already set up in the helper. Visit this URL in your browser:

```
https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=860wag4c0zsfjc&redirect_uri=http%3A//localhost%3A8000/callback&scope=r_liteprofile%20r_emailaddress%20w_member_social%20r_basicprofile%20r_fullprofile%20w_ugcpost%20r_1st_connections_size%20r_member_connections%20w_messaging
```

#### Step 2: Authorize the App

1. Click the link above or copy-paste it into your browser
2. Sign in to LinkedIn (if not already signed in)
3. Click "Allow" to authorize the app
4. You'll be redirected to `http://localhost:8000/callback?code=YOUR_CODE_HERE`

#### Step 3: Copy the Authorization Code

From the redirect URL, copy the `code` parameter value. It looks something like:

```
AQTnd2mqcHRKWyzmFbPwm6zrB190brXnoemg9D-JdoWc-KI2HqQUA3jATi_ekQAzBbm2N5nxVxl5qSr6OV3lDnu2ScgjVxEwSKAulWDFjykb0qg4SFdoqOjFDqTvXoVILCKsX7zhztUmV9nbgRJtn9dcfMH-4vfjRyWo6LirvBIHmzcxYrMPrjsGKMHn1uirn7jAp-lR6BUciC1lUfY
```

#### Step 4: Exchange Code for Token

Use the provided exchange script:

```bash
cd /Users/akvinayaktiwari/MCPServers/linkedin-mcp-server
uv run python exchange_token.py
```

Then paste your authorization code when prompted.

**Or pass it directly:**

```bash
uv run python exchange_token.py "AQTnd2mqcHRKWyzmFbPwm6zrB..."
```

The script will output your access token:

```
============================================================
SUCCESS! Access Token Obtained
============================================================

Access Token:
AQXrs1aBc1dEfGhIjKlMnOpQrStUvWxYzAbCdEfGhIjK...

Expires In: 5184000 seconds
Token Type: Bearer
```

#### Step 5: Update Your .env File

```bash
nano .env
```

Replace the placeholder with your actual token:

```env
LINKEDIN_ACCESS_TOKEN=AQXrs1aBc1dEfGhIjKlMnOpQrStUvWxYzAbCdEfGhIjK...
```

Save the file: `Ctrl+X`, then `Y`, then `Enter`

---

### Option 3: Direct Python Exchange (Advanced)

If you already have an authorization code and want to exchange it directly:

```python
import urllib.request
import urllib.parse
import json

data = urllib.parse.urlencode({
    'grant_type': 'authorization_code',
    'code': 'YOUR_CODE_HERE',
    'redirect_uri': 'http://localhost:8000/callback',
    'client_id': 'YOUR_CLIENT_ID',
    'client_secret': 'YOUR_CLIENT_SECRET'
}).encode()

req = urllib.request.Request(
    'https://www.linkedin.com/oauth/v2/accessToken',
    data=data
)
req.add_header('Content-Type', 'application/x-www-form-urlencoded')

response = urllib.request.urlopen(req)
result = json.loads(response.read().decode())
print(f"Access Token: {result['access_token']}")
```

---

## Verify Your Token Works

After updating .env, test the server:

```bash
cd /Users/akvinayaktiwari/MCPServers/linkedin-mcp-server
uv run python server.py
```

You should see the server starting. If there are auth errors, your token is invalid or expired.

---

## Troubleshooting

### "Error: invalid_grant"

The authorization code has expired or been used already.

**Solution:** Get a fresh code by revisiting the authorization URL and reauthorizing the app.

### "Error: 401 Unauthorized"

Your access token is invalid or has expired.

**Solution:** 
1. Get a fresh authorization code
2. Exchange it for a new access token
3. Update your .env file

### "Connection refused on localhost:8000"

The OAuth callback server couldn't start.

**Solution:** 
- Make sure port 8000 isn't in use: `lsof -i :8000`
- Use the manual method instead

### Authorization URL doesn't work

**Solution:**
- Make sure you're signed into your LinkedIn account first
- Check that your LinkedIn Developer account has the app configured
- Make sure the client_id and redirect_uri are correct

---

## Token Expiration

LinkedIn access tokens expire after 2 months. When yours expires:

1. Repeat the authorization process to get a fresh token
2. Update your `.env` file with the new token
3. Restart any running servers

---

## Security Best Practices

- ⚠️ **Never commit `.env` files** with real tokens to version control
- ⚠️ **Never share your access tokens** publicly
- ✓ Use environment-specific tokens (dev, staging, prod)
- ✓ Rotate tokens regularly
- ✓ Keep your `.env` file in `.gitignore` (already configured)

---

## Helpful Links

- [LinkedIn Developer Portal](https://www.linkedin.com/developers/)
- [LinkedIn OAuth 2.0 Documentation](https://learn.microsoft.com/en-us/linkedin/shared/authentication/authentication)
- [LinkedIn API Reference](https://learn.microsoft.com/en-us/linkedin/shared/api-reference/api-reference)
