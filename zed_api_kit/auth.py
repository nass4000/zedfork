import asyncio
import base64
import logging
from urllib.parse import urlparse, parse_qs, quote
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
import webbrowser

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Credentials:
    def __init__(self, user_id: int, access_token: str):
        self.user_id = user_id
        self.access_token = access_token

class OAuthCallbackHandler(BaseHTTPRequestHandler):
    callback_data = None

    def do_GET(self):
        query = urlparse(self.path).query
        params = parse_qs(query)

        if 'user_id' in params and 'access_token' in params:
            OAuthCallbackHandler.callback_data = (
                params['user_id'][0],
                params['access_token'][0]
            )

            self.send_response(302)
            self.send_header('Location', 'https://cloud.zed.dev/native_app_signin_succeeded')
            self.end_headers()
        else:
            self.send_response(400)
            self.end_headers()

    def log_message(self, format, *args):
        # Suppress log messages
        pass

async def authenticate_with_browser() -> Credentials:
    # 1. Generate RSA keypair (2048 bits)
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()

    # 2. Serialize public key to PKCS#1 DER and then Base64 encode it (URL safe)
    public_key_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.PKCS1
    )
    # The result of base64 encoding contains + and / if not url safe,
    # but we use urlsafe_b64encode which uses - and _.
    # However, it might contain padding = which should be percent encoded in URL params if not handled by browser.
    # We will quote it just in case.
    public_key_string = base64.urlsafe_b64encode(public_key_bytes).decode('utf-8')

    # 3. Start local server
    # Use port 0 to get a random available port
    server = HTTPServer(('127.0.0.1', 0), OAuthCallbackHandler)
    port = server.server_address[1]

    # Start server in a thread
    thread = Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()

    try:
        # 4. Construct URL and open browser
        encoded_public_key = quote(public_key_string)
        url = f"https://cloud.zed.dev/native_app_signin?native_app_port={port}&native_app_public_key={encoded_public_key}"
        logger.info(f"Opening browser for authentication: {url}")
        webbrowser.open(url)

        # 5. Wait for callback
        # Poll for callback data
        for _ in range(120): # Wait up to 120 seconds
            if OAuthCallbackHandler.callback_data:
                break
            await asyncio.sleep(1)

        if not OAuthCallbackHandler.callback_data:
            raise TimeoutError("Authentication timed out")

        user_id_str, encrypted_access_token = OAuthCallbackHandler.callback_data

        # 6. Decrypt access token
        # The encrypted token is base64 encoded
        encrypted_bytes = base64.urlsafe_b64decode(encrypted_access_token)

        # Decrypt using OAEP SHA-256 padding (as per V1 in rust code)
        try:
            access_token_bytes = private_key.decrypt(
                encrypted_bytes,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
        except Exception:
            # Fallback to PKCS1v15 if OAEP fails (mimicking Rust V0/V1 logic)
            access_token_bytes = private_key.decrypt(
                encrypted_bytes,
                padding.PKCS1v15()
            )

        access_token = access_token_bytes.decode('utf-8')

        return Credentials(int(user_id_str), access_token)

    finally:
        server.shutdown()
        server.server_close()
