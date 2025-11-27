from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
import os

from zed_api_kit.auth import authenticate_with_browser
from zed_api_kit.llm import LlmClient
from zed_api_kit.models import CompletionBody

app = FastAPI()

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# In-memory storage for credentials
credentials_store = {}

class LoginResponse(BaseModel):
    user_id: int
    access_token: str

@app.get("/")
async def read_root():
    return FileResponse(os.path.join(static_dir, "index.html"))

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

def run():
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    run()
