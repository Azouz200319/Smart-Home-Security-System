import asyncio
from aiocoap import *
from aiocoap import resource
import requests
import datetime
import os

# Telegram Bot Info
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
SERVER_IP = os.environ.get("SERVER_IP", "127.0.0.1")

def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message}
    try:
        response = requests.post(url, data=data)
        print("[TELEGRAM] Message sent.", response.json())
    except Exception as e:
        print("[TELEGRAM] Error:", e)

class AlertResource(resource.Resource):
    latest_image_path = None  # Store the path of the latest image

    async def render_post(self, request):
        try:
            # Save the image as a JPEG file
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"alert_{timestamp}.jpg"
            with open(filename, "wb") as f:
                f.write(request.payload)

            # Update the path of the latest image
            AlertResource.latest_image_path = filename
            print(f"[SERVER] Alert image saved as {filename}")

            # Send Telegram message
            alert_msg = "⚠️ ALERT: Unknown person detected at home!"
            send_telegram_alert(alert_msg)

            return Message(code=CONTENT, payload=b"Alert received and image saved")
        except Exception as e:
            print("[ERROR]", e)
            return Message(code=INTERNAL_SERVER_ERROR, payload=b"Failed to process alert")

class SuspiciousImageResource(resource.Resource):
    async def render_get(self, request):
        try:
            if AlertResource.latest_image_path and os.path.exists(AlertResource.latest_image_path):
                with open(AlertResource.latest_image_path, "rb") as f:
                    image_data = f.read()
                print(f"[SERVER] Sending latest suspicious image: {AlertResource.latest_image_path}")
                return Message(code=CONTENT, payload=image_data)
            else:
                print("[SERVER] No suspicious image available.")
                return Message(code=NOT_FOUND, payload=b"No suspicious image available.")
        except Exception as e:
            print("[ERROR]", e)
            return Message(code=INTERNAL_SERVER_ERROR, payload=b"Failed to send image")

async def main():
    root = resource.Site()
    root.add_resource(['alert'], AlertResource())
    root.add_resource(['suspicious_image'], SuspiciousImageResource())  # New resource for image

    # Bind to a specific IP (set SERVER_IP to your PC's local IP)
    bind_address = (SERVER_IP, 5687)
    print(f"[SERVER] CoAP server is running on coap://{bind_address[0]}:{bind_address[1]}/alert")
    print(f"[SERVER] CoAP server is also serving images on coap://{bind_address[0]}:{bind_address[1]}/suspicious_image")

    await Context.create_server_context(root, bind=bind_address)
    await asyncio.get_running_loop().create_future()

if __name__ == "__main__":
    asyncio.run(main())
