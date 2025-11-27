# Zed API Kit

This project allows you to use the Zed AI API directly from a Python environment, including a browser-based authentication flow similar to the Zed IDE.

## Features

- **Browser Authentication**: Log in securely using your Zed account via the browser.
- **LLM Access**: Proxy requests to Zed's hosted LLM models (e.g., Claude 3.5 Sonnet).
- **Web GUI**: A simple chat interface to interact with the LLM.

## Installation

1.  Clone this repository or copy the `zed_api_kit` folder.
2.  Install the required dependencies:

    ```bash
    pip install fastapi uvicorn pydantic cryptography aiohttp requests
    ```

## Usage

### Running the GUI

To start the server and automatically open the chat interface in your browser:

```bash
python3 run_gui.py
```

### Authentication

1.  Click "Login with Zed" in the GUI.
2.  A new browser tab will open asking you to sign in to Zed.
3.  Once authorized, you will be redirected, and the GUI will show "Logged in".

### Chatting

1.  Type your message in the input box.
2.  Click "Send" to chat with the default model (Claude 3.5 Sonnet).

## API Endpoints

You can also use the API directly:

-   `GET /auth/login`: Starts the login flow and returns credentials.
-   `POST /llm/complete`: Sends a completion request. Requires authentication.

## Project Structure

-   `zed_api_kit/auth.py`: Handles the cryptographic authentication flow.
-   `zed_api_kit/llm.py`: Handles token exchange and LLM API requests.
-   `zed_api_kit/main.py`: The FastAPI application server.
-   `zed_api_kit/static/index.html`: The frontend code.
