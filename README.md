# LinkedIn MCP Server

A powerful Model Context Protocol (MCP) server that exposes LinkedIn tools to AI assistants like Claude, Cursor, and other LLM-powered tools. This server enables seamless integration of LinkedIn capabilities into your AI workflows.

## Features

The server implements 5 core LinkedIn tools:

- **`get_my_profile`** — Retrieve your LinkedIn profile information
- **`search_jobs`** — Search for jobs in LinkedIn with filters
- **`create_post`** — Create public LinkedIn posts
- **`get_connections`** — Retrieve your first-degree connections
- **`send_message`** — Send direct messages to connections

All tools are fully async, error-resilient, and optimized for real-time use with AI assistants.

## Prerequisites

- Python 3.12 or higher
- `uv` package manager ([install uv](https://docs.astral.sh/uv/))
- A LinkedIn Developer account with API access
- LinkedIn API credentials (access token)

## Setup Instructions

### 1. Get a LinkedIn Access Token

You have two options:

#### Option A: Automated OAuth Flow (Recommended)

Use the built-in OAuth handler script to automatically obtain a token:

```bash
python3 oauth_handler.py
```

This script will:
1. Start a local OAuth callback server
2. Open your browser to LinkedIn's authorization page
3. Automatically exchange the authorization code for an access token
4. Automatically save the token to your `.env` file

Just authorize the app and the token will be saved automatically!

#### Option B: Manual Token Generation

1. Visit the [LinkedIn Developer Portal](https://www.linkedin.com/developers/)
2. Create a new app or select an existing one
3. Go to the "Auth" tab and generate an access token
4. Copy the token to your clipboard

### 2. Clone/Setup the Project

```bash
cd linkedin-mcp-server
uv sync
```

### 3. Configure Environment

Create a `.env` file in the project root (copy from `.env.example`):

```bash
cp .env.example .env
```

Then edit `.env` and paste your LinkedIn access token:

```
LINKEDIN_ACCESS_TOKEN=your_actual_token_here
```

**⚠️ Important**: Never commit the `.env` file to version control. The `.gitignore` file is already configured to exclude it.

### 4. Run the Server

```bash
uv run python server.py
```

You should see output indicating the MCP server is running and ready to accept connections.

## Integration with Claude Desktop

To use this MCP server with Claude Desktop:

1. Open Claude Desktop's configuration file:
   - **macOS**: `~/Library/Application\ Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **Linux**: `~/.config/Claude/claude_desktop_config.json`

2. Add the following configuration block (replace `/ABSOLUTE/PATH` with your actual project path):

```json
{
  "mcpServers": {
    "linkedin-mcp": {
      "command": "uv",
      "args": ["run", "python", "server.py"],
      "cwd": "/ABSOLUTE/PATH/TO/linkedin-mcp-server",
      "env": {
        "LINKEDIN_ACCESS_TOKEN": "your_token_here"
      }
    }
  }
}
```

3. Restart Claude Desktop
4. The LinkedIn tools will now be available to Claude

## Integration with Cursor

To use this MCP server with Cursor:

1. Open Cursor's settings (⌘, on macOS)
2. Navigate to MCP settings
3. Add a new MCP server with the following configuration:

```json
{
  "mcpServers": {
    "linkedin-mcp": {
      "command": "uv",
      "args": ["run", "python", "server.py"],
      "cwd": "/ABSOLUTE/PATH/TO/linkedin-mcp-server",
      "env": {
        "LINKEDIN_ACCESS_TOKEN": "your_token_here"
      }
    }
  }
}
```

4. Save and restart Cursor
5. The LinkedIn tools will now be available in Cursor

## Testing the Server

To test the server with the MCP Inspector:

```bash
uvx @modelcontextprotocol/inspector uv run python server.py
```

This opens an interactive browser-based inspector where you can test all the tools in real-time.

### Example Tool Calls

Once connected to the server, you can invoke tools like:

**Search for jobs:**
```
search_jobs(keywords="Python Developer", location="San Francisco", count=5)
```

**Create a post:**
```
create_post(text="Excited to announce my new role at XYZ Company!", author_urn="urn:li:person:XXXXXX")
```

**Get connections:**
```
get_connections()
```

**Send a message:**
```
send_message(recipient_urn="urn:li:person:XXXXXX", message_text="Hi! Let's connect!")
```

## Project Structure

```
linkedin-mcp-server/
├── server.py              # Main MCP server with LinkedIn tools
├── pyproject.toml         # Project configuration
├── .env.example           # Example environment variables (safe to commit)
├── .env                   # Actual environment variables (DO NOT COMMIT)
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## API Reference

### Tool: get_my_profile

Retrieves the logged-in user's LinkedIn profile information.

**No parameters required.**

**Returns:** Profile data including name, email, headline, and profile picture.

---

### Tool: search_jobs

Search for jobs on LinkedIn with optional filters.

**Parameters:**
- `keywords` (string, required): Job search keywords
- `location` (string, optional): Job location filter (default: "India")
- `count` (integer, optional): Number of results to return (default: 10, max: 25)

**Returns:** List of job postings matching the criteria.

---

### Tool: create_post

Create a public LinkedIn post.

**Parameters:**
- `text` (string, required): Post content (max 3000 characters)
- `author_urn` (string, required): Author URN (format: "urn:li:person:XXXXXX")

**Returns:** Confirmation with the created post ID.

---

### Tool: get_connections

Retrieve your first-degree LinkedIn connections.

**No parameters required.**

**Returns:** List of connection profiles.

---

### Tool: send_message

Send a direct message to a LinkedIn connection.

**Parameters:**
- `recipient_urn` (string, required): Recipient URN (format: "urn:li:person:XXXXXX")
- `message_text` (string, required): Message content (max 1000 characters)

**Returns:** Confirmation of sent message.

---

## Troubleshooting

### "LINKEDIN_ACCESS_TOKEN environment variable is not set"

Make sure you've created a `.env` file with a valid token. Check the Setup Instructions section above.

### "HTTP 401: Unauthorized"

Your access token is invalid or expired. Generate a new one from the [LinkedIn Developer Portal](https://www.linkedin.com/developers/).

### "Connection refused"

Make sure the server is running with `uv run python server.py` and is accessible on the configured port.

### Tools not appearing in Claude/Cursor

1. Restart the AI assistant application
2. Check that the `cwd` path in the config is correct
3. Verify the token is valid by running `uv run python server.py` directly

## OAuth Token Management

### Using the OAuth Handler

The project includes an automated OAuth handler (`oauth_handler.py`) for obtaining access tokens:

```bash
python3 oauth_handler.py
```

**Features:**
- Automatic browser-based authorization flow
- Handles OAuth callback on `http://localhost:8000`
- Automatically exchanges authorization code for access token
- Directly updates `.env` file with new token
- No manual token copying/pasting required

**Requirements:**
- Your LinkedIn app must have `http://localhost:8000/callback` registered as an authorized redirect URI
- Scopes should include: `openid`, `profile`, `email`

### Token Refresh

LinkedIn access tokens are long-lived. To refresh your token:

1. Run `python3 oauth_handler.py` again
2. Authorize the app (even if you've already authorized it)
3. New token will be generated and saved to `.env`

## Security Considerations

- **Never commit `.env` files** containing real credentials
- Use environment-specific tokens for different environments (dev, staging, production)
- Rotate your access tokens regularly
- Use a secrets manager in production environments
- Restrict token permissions to only required scopes

## Development

To add new LinkedIn tools:

1. Add a new async function decorated with `@mcp.tool()`
2. Include clear docstrings describing functionality and parameters
3. Use `httpx.AsyncClient` for API calls
4. Include error handling for HTTP exceptions
5. Test with the MCP Inspector before deployment

## License

MIT - Feel free to use and modify as needed.

## Support

For issues or questions:
- Check the [MCP Documentation](https://modelcontextprotocol.io/)
- Review [LinkedIn Official API Docs](https://learn.microsoft.com/en-us/linkedin/shared/api-reference/api-reference?context=linkedin/context)
- File an issue on the project repository
