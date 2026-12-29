# Face Recognition Alert System (CoAP + Telegram)

Recognizes known faces from a camera stream. When an unknown person appears, it saves a photo,
sends it to a CoAP server and triggers a Telegram alert.

## Files

| File | Role |
|---|---|
| `add_face.py` | Register a known person from a photo |
| `admin.py` | Desktop panel to manage known people and view suspicious photos |
| `recognize.py` | Watch the camera and report unknown faces |
| `server.py` | CoAP server: receives alerts, serves the latest image, sends Telegram messages |
| `client.py` | Download the latest suspicious image |

## Installation

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Set these environment variables in each terminal:

| Variable | Needed by | Meaning |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | server | Token from @BotFather |
| `TELEGRAM_CHAT_ID` | server | Chat that receives alerts |
| `SERVER_IP` | server, recognize, client | Local IP of the server PC |
| `CAMERA_URL` | recognize | Video stream URL, for example from a phone IP camera app |

Linux/macOS: `export SERVER_IP=192.168.1.10`  
Windows PowerShell: `$env:SERVER_IP="192.168.1.10"`

## Usage

```bash
python add_face.py     # 1. register known people
python server.py       # 2. start the server
python recognize.py    # 3. start recognition (second terminal)
python client.py       # optional: fetch the latest alert image
python admin.py        # optional: admin panel
```

## Privacy

Face embeddings and captured photos are biometric personal data. They are excluded from this
repository. Only register people who have agreed to it.
