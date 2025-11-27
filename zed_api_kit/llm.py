import aiohttp
import logging
from typing import Optional
from zed_api_kit.models import CompletionBody

logger = logging.getLogger(__name__)

class LlmClient:
    def __init__(self, user_id: int, access_token: str, base_url: str = "https://cloud.zed.dev"):
        self.user_id = user_id
        self.access_token = access_token
        self.base_url = base_url
        self.llm_token = None

    async def get_llm_token(self) -> str:
        """
        Fetches a fresh LLM token using the user's credentials.
        """
        url = f"{self.base_url}/client/llm_tokens"
        headers = {
            "Authorization": f"{self.user_id} {self.access_token}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers) as response:
                if response.status != 200:
                    text = await response.text()
                    raise Exception(f"Failed to fetch LLM token: {response.status} {text}")

                data = await response.json()

                token_obj = data.get("token")
                if isinstance(token_obj, str):
                    return token_obj
                elif isinstance(token_obj, list) and len(token_obj) > 0:
                    return token_obj[0]
                elif isinstance(token_obj, dict) and "0" in token_obj:
                     return token_obj["0"]
                else:
                    return str(token_obj)

    async def complete(self, body: CompletionBody):
        """
        Sends a completion request to Zed AI.
        """
        if not self.llm_token:
            self.llm_token = await self.get_llm_token()

        url = "https://cloud.zed.dev/completions"

        headers = {
            "Authorization": f"Bearer {self.llm_token}",
            "Content-Type": "application/json",
            "x-zed-client-supports-status-messages": "true"
        }

        # Use model_dump if available (Pydantic v2), else dict (v1)
        try:
            json_body = body.model_dump(exclude_none=True)
        except AttributeError:
            json_body = body.dict(exclude_none=True)

        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=json_body) as response:
                if response.status == 401:
                     # Token might be expired. Refresh and retry.
                     self.llm_token = await self.get_llm_token()
                     headers["Authorization"] = f"Bearer {self.llm_token}"
                     async with session.post(url, headers=headers, json=json_body) as retry_response:
                         if retry_response.status != 200:
                             text = await retry_response.text()
                             raise Exception(f"Failed completion: {retry_response.status} {text}")
                         return await retry_response.json()

                if response.status != 200:
                    text = await response.text()
                    raise Exception(f"Failed completion: {response.status} {text}")

                results = []
                async for line in response.content:
                    if line.strip():
                        try:
                            results.append(line.decode('utf-8'))
                        except:
                            pass
                return results
