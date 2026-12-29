import asyncio
import os
from aiocoap import Context, Message, GET

# Get the latest suspicious image from the server
async def get_suspicious_image():
    protocol = await Context.create_client_context()
    uri = f"coap://{os.environ.get('SERVER_IP', '127.0.0.1')}:5687/suspicious_image"

    request = Message(code=GET, uri=uri)
    response = await protocol.request(request).response

    # Save the image if it is received
    if response.code.is_successful():
        with open("downloaded_suspicious.jpg", "wb") as image_file:
            image_file.write(response.payload)
        print("[CLIENT] Suspicious image downloaded: downloaded_suspicious.jpg")
    else:
        print("[CLIENT] No suspicious image available or an error occurred.")

# Run the client
asyncio.run(get_suspicious_image())
