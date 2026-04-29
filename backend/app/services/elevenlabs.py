import os
import requests

def generate_signed_url(agent_id: str) -> str:
    """Call ElevenLabs REST API to get a signed conversation URL for the given agent."""
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise ValueError("ELEVENLABS_API_KEY environment variable is not set")

    url = f"https://api.elevenlabs.io/v1/convai/conversation/get_signed_url"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
    }
    params = {"agent_id": agent_id}

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    data = response.json()
    return data["signed_url"]
