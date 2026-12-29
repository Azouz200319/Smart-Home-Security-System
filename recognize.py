import cv2
import numpy as np
import torch
from facenet_pytorch import MTCNN, InceptionResnetV1
import asyncio
from aiocoap import Context, Message, POST
import uuid
import os

# Initialize models
device = 'cuda' if torch.cuda.is_available() else 'cpu'
mtcnn = MTCNN(keep_all=True, device=device)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)

# Load known embeddings
known_embeddings = []
known_names = []

if os.path.exists("embeddings"):
    for name in os.listdir("embeddings"):
        path = os.path.join("embeddings", name)
        for file in os.listdir(path):
            emb = torch.load(os.path.join(path, file))
            known_embeddings.append(emb)
            known_names.append(name)
else:
    os.makedirs("embeddings")

# Create Suspicious folder if not exists
if not os.path.exists("Suspicious"):
    os.makedirs("Suspicious")

# Track last unknown face detection state
last_unknown_name = None

# Compare embeddings
def is_same_person(emb1, emb2, threshold=0.6):
    return torch.norm(emb1 - emb2).item() < threshold

# Face recognition
def recognize_face(frame):
    global last_unknown_name
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    boxes, _ = mtcnn.detect(rgb)
    if boxes is None:
        print("[INFO] No face detected")
        last_unknown_name = None
        return None, False

    for box in boxes:
        face_tensor = mtcnn.extract(rgb, [box], save_path=None)
        if face_tensor is None:
            continue

        embedding = resnet(face_tensor.to(device)).detach().cpu()

        # Compare to known
        matches = [torch.norm(embedding - emb) for emb in known_embeddings]
        if matches and min(matches) < 0.8:
            last_unknown_name = None
            return known_names[matches.index(min(matches))], False

        # Handle unknown: Only alert if the previous "unknown" face is different
        if last_unknown_name != "Unknown":
            last_unknown_name = "Unknown"
            return "Unknown", True

        return "Unknown", False

    return None, False

# Send alert
async def send_alert(image_bytes):
    protocol = await Context.create_client_context()
    uri = f"coap://{os.environ.get('SERVER_IP', '127.0.0.1')}:5687/alert"
    request = Message(code=POST, payload=image_bytes, uri=uri)
    response = await protocol.request(request).response
    print(f"[CLIENT] Alert sent. Server response: {response.payload.decode()}")

# Main loop
print("[INFO] Starting face recognition system...")
camera_url = os.environ.get("CAMERA_URL", "http://192.168.43.1:8080/video")
cap = cv2.VideoCapture(camera_url)

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    name, alert_needed = recognize_face(frame)

    if alert_needed:
        print(f"[ALERT] Unknown person detected!")
        filename = os.path.join("Suspicious", f"suspicious_{uuid.uuid4()}.jpg")
        cv2.imwrite(filename, frame)

        with open(filename, "rb") as f:
            image_data = f.read()

        asyncio.run(send_alert(image_data))
    else:
        print(f"[INFO] Detected: {name}")

cap.release()
