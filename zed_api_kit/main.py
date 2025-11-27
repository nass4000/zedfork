from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Any
import webbrowser
import uvicorn

from zed_api_kit.auth import authenticate_with_browser
from zed_api_kit.llm import LlmClient, CompletionBody

app = FastAPI()

# In-memory storage for credentials
credentials_store = {}

class LoginResponse(BaseModel):
    user_id: int
    access_token: str

@app.get("/auth/login", response_model=LoginResponse)
async def login():
    """
    Initiates the browser-based login flow.
    Returns the user credentials.
    """
    try:
        credentials = await authenticate_with_browser()
        credentials_store["user_id"] = credentials.user_id
        credentials_store["access_token"] = credentials.access_token
        return LoginResponse(user_id=credentials.user_id, access_token=credentials.access_token)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/llm/complete")
async def complete(body: CompletionBody):
    """
    Proxies the completion request to Zed AI.
    """
    if "access_token" not in credentials_store:
        raise HTTPException(status_code=401, detail="Not authenticated. Call /auth/login first.")

    try:
        client = LlmClient(
            user_id=credentials_store["user_id"],
            access_token=credentials_store["access_token"]
        )
        response = await client.complete(body)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
