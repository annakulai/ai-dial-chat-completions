import json
import aiohttp
import requests

# from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT, API_KEY
from task.models.message import Message
from task.models.role import Role


class DialClient:
    _endpoint: str
    _api_key: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, messages: list[Message]) -> Message:
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }

        request_data = {
            "messages": [msg.to_dict() for msg in messages]
        }

        response = requests.post(
            url=self._endpoint,
            headers=headers,
            json=request_data
        )

        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}: {response.text}")

        response_json = response.json()
        content = response_json["choices"][0]["message"]["content"]
        print(content)

        return Message(role=Role.AI, content=content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }

        request_data = {
            "stream": True,
            "messages": [msg.to_dict() for msg in messages]
        }

        contents = []

        async with aiohttp.ClientSession() as session:
            async with session.post(
                    url=self._endpoint,
                    json=request_data,
                    headers=headers
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"HTTP {response.status}: {error_text}")

                async for line in response.content:
                    line = line.decode('utf-8').strip()

                    if not line:
                        continue

                    if line.startswith("data: "):
                        data = line[6:]  # Remove "data: " prefix

                        # Check for final chunk
                        if data == "[DONE]":
                            break

                        try:
                            # Parse JSON chunk
                            chunk_json = json.loads(data)

                            # Extract content from chunk
                            if "choices" in chunk_json and len(chunk_json["choices"]) > 0:
                                delta = chunk_json["choices"][0].get("delta", {})
                                if "content" in delta:
                                    content_chunk = delta["content"]
                                    print(content_chunk, end="", flush=True)
                                    contents.append(content_chunk)

                        except json.JSONDecodeError:
                            # Skip malformed JSON
                            continue

        print()

        full_content = "".join(contents)
        return Message(role=Role.AI, content=full_content)