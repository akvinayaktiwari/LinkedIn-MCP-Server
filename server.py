"""
LinkedIn MCP Server

A Model Context Protocol server that exposes LinkedIn tools to AI assistants like Claude or Cursor.
Implements the following tools:
- get_my_profile: Retrieve logged-in user's profile information
- search_jobs: Search for jobs on LinkedIn
- create_post: Create a public LinkedIn post
- get_connections: Get list of first-degree connections
- send_message: Send a LinkedIn message to a connection
"""

import os
import httpx
from typing import Optional
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# Load environment variables from .env file
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("linkedin-mcp")

# Configuration
LINKEDIN_API_BASE = "https://api.linkedin.com/v2"
LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")

# Verify token is loaded
if not LINKEDIN_ACCESS_TOKEN:
    raise ValueError("LINKEDIN_ACCESS_TOKEN environment variable is not set. Please check your .env file.")


def get_auth_headers() -> dict:
    """Get authorization headers for LinkedIn API requests."""
    return {
        "Authorization": f"Bearer {LINKEDIN_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }


@mcp.tool()
async def get_my_profile() -> str:
    """
    Retrieve the logged-in user's LinkedIn profile information.
    
    Returns the user's basic profile data including name, email, headline, and profile picture.
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{LINKEDIN_API_BASE}/userinfo",
                headers=get_auth_headers(),
            )
            response.raise_for_status()
            profile = response.json()
            return f"Profile retrieved successfully: {profile}"
    except httpx.HTTPStatusError as e:
        return f"Error retrieving profile (HTTP {e.response.status_code}): {e.response.text}"
    except httpx.RequestError as e:
        return f"Error connecting to LinkedIn API: {str(e)}"


@mcp.tool()
async def search_jobs(
    keywords: str,
    location: str = "India",
    count: int = 10,
) -> str:
    """
    Search for jobs on LinkedIn.
    
    Args:
        keywords: Job search keywords (e.g., "Python Developer", "Data Scientist")
        location: Job location filter (default: "India")
        count: Number of results to return (default: 10, max: 25)
    
    Returns a list of matching job postings with titles, companies, and descriptions.
    """
    if count > 25:
        count = 25
    if count < 1:
        count = 1
    
    try:
        async with httpx.AsyncClient() as client:
            params = {
                "keywords": keywords,
                "location": location,
                "count": count,
            }
            response = await client.get(
                f"{LINKEDIN_API_BASE}/jobSearch",
                headers=get_auth_headers(),
                params=params,
            )
            response.raise_for_status()
            jobs = response.json()
            return f"Found {len(jobs.get('elements', []))} jobs for '{keywords}' in {location}: {jobs}"
    except httpx.HTTPStatusError as e:
        return f"Error searching jobs (HTTP {e.response.status_code}): {e.response.text}"
    except httpx.RequestError as e:
        return f"Error connecting to LinkedIn API: {str(e)}"


@mcp.tool()
async def create_post(
    text: str,
    author_urn: str,
) -> str:
    """
    Create a public LinkedIn post.
    
    Args:
        text: The content of the post (max 3000 characters)
        author_urn: The author's URN (format: "urn:li:person:XXXXXX")
    
    Returns confirmation of the created post with its ID.
    """
    if len(text) > 3000:
        return "Error: Post text exceeds 3000 character limit"
    
    if len(text) < 1:
        return "Error: Post text cannot be empty"
    
    try:
        payload = {
            "author": author_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": text,
                    },
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC",
            },
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{LINKEDIN_API_BASE}/ugcPosts",
                headers=get_auth_headers(),
                json=payload,
            )
            response.raise_for_status()
            post = response.json()
            return f"Post created successfully: {post}"
    except httpx.HTTPStatusError as e:
        return f"Error creating post (HTTP {e.response.status_code}): {e.response.text}"
    except httpx.RequestError as e:
        return f"Error connecting to LinkedIn API: {str(e)}"


@mcp.tool()
async def get_connections() -> str:
    """
    Retrieve a list of the logged-in user's first-degree LinkedIn connections.
    
    Returns a list of connection profiles including names, titles, and companies.
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{LINKEDIN_API_BASE}/connections",
                headers=get_auth_headers(),
            )
            response.raise_for_status()
            connections = response.json()
            count = len(connections.get("elements", []))
            return f"Retrieved {count} connections: {connections}"
    except httpx.HTTPStatusError as e:
        return f"Error retrieving connections (HTTP {e.response.status_code}): {e.response.text}"
    except httpx.RequestError as e:
        return f"Error connecting to LinkedIn API: {str(e)}"


@mcp.tool()
async def send_message(
    recipient_urn: str,
    message_text: str,
) -> str:
    """
    Send a direct message to a LinkedIn connection.
    
    Args:
        recipient_urn: The recipient's URN (format: "urn:li:person:XXXXXX")
        message_text: The message content (max 1000 characters)
    
    Returns confirmation of the sent message.
    """
    if len(message_text) > 1000:
        return "Error: Message text exceeds 1000 character limit"
    
    if len(message_text) < 1:
        return "Error: Message text cannot be empty"
    
    try:
        payload = {
            "recipients": [recipient_urn],
            "subject": "",
            "body": message_text,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{LINKEDIN_API_BASE}/messages",
                headers=get_auth_headers(),
                json=payload,
            )
            response.raise_for_status()
            result = response.json()
            return f"Message sent successfully: {result}"
    except httpx.HTTPStatusError as e:
        return f"Error sending message (HTTP {e.response.status_code}): {e.response.text}"
    except httpx.RequestError as e:
        return f"Error connecting to LinkedIn API: {str(e)}"


if __name__ == "__main__":
    mcp.run()
