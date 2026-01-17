import os
import time
import re 
import io
import qrcode
import requests

URL_RE = re.compile(
    r'(?i)\b('
    r'(?:https?://|www\.)'
    r'[a-z0-9\-]+(?:\.[a-z0-9\-]+)+'
    r'(?:/[^\s<>"\']*)?'
    r')\b'
)

def extract_links(text: str) -> list[str]:
    if not text:
        return []
    links = URL_RE.findall(text)
    norm = []
    for u in links:
        if u.lower().startswith("www."):
            u = "https://" + u
        norm.append(u)
    return norm

def make_qr_png_bytes(link: str) -> bytes:
    img = qrcode.make(link)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def send_photo(chat_id: str, png_bytes: bytes, caption: str = ""):
    url = f"{BASE}/sendPhoto"
    files = {"photo": ("qrcode.png", png_bytes, "image/png")}
    data = {"chat_id": chat_id, "caption": caption}
    r = requests.post(url, data=data, files=files, timeout=30)
    r.raise_for_status()
    return r.json()

BOT_TOKEN = "" # Your telegram bot ID.
ALLOWED_CHAT_ID = "" # Your Chat ID (If you want to use with group).  

BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"

def get_updates(offset=None, timeout=30):
    params = {"timeout": timeout, "allowed_updates": ["message", "edited_message", "channel_post", "callback_query"]}
    if offset is not None:
        params["offset"] = offset
    r = requests.get(f"{BASE}/getUpdates", params=params, timeout=timeout + 10)
    r.raise_for_status()
    return r.json()

def extract_text(update: dict) -> str:
    # message / edited_message / channel_post
    msg = update.get("message") or update.get("edited_message") or update.get("channel_post")
    if msg:
        if "text" in msg:
            return msg["text"]
        if "caption" in msg:
            return msg["caption"]
        # text olmayan içerikler için kısa özet
        for k in ("photo", "document", "sticker", "video", "voice", "audio", "location", "contact"):
            if k in msg:
                return f"<{k} received>"
        return "<message received>"
    # callback_query
    cq = update.get("callback_query")
    if cq:
        return f"<callback_query: {cq.get('data')}>"
    return "<unknown update>"

def get_chat_id(update: dict):
    msg = update.get("message") or update.get("edited_message") or update.get("channel_post")
    if msg and "chat" in msg:
        return str(msg["chat"]["id"])
    cq = update.get("callback_query")
    if cq and "message" in cq and "chat" in cq["message"]:
        return str(cq["message"]["chat"]["id"])
    return None

def main():
    print("Listening (getUpdates long polling)... Ctrl+C to stop.")
    offset = None

    while True:
        try:
            data = get_updates(offset=offset, timeout=30)
            if not data.get("ok"):
                print("Telegram API error:", data)
                time.sleep(1)
                continue

            for upd in data.get("result", []):
                offset = upd["update_id"] + 1

                chat_id = get_chat_id(upd)
                if ALLOWED_CHAT_ID and chat_id != str(ALLOWED_CHAT_ID):
                    continue

                text = extract_text(upd)
                print(f"[chat_id={chat_id}] {text}")

                links = extract_links(text)
            
                if links:
                    print(f"[LINK DETECTED] {links}") 
                    # ilk linki QR'a çevirip geri yolla
                    link = links[0]
                    try:
                        png = make_qr_png_bytes(link)
                        send_photo(chat_id, png, caption=f"QR for: {link}")
                        print("[QR SENT]")
                    except Exception as e:
                        print("Failed to generate/send QR:", e)   

        except requests.exceptions.ReadTimeout:
            # long polling normal
            continue
        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception as e:
            print("Error:", e)
            time.sleep(1)

if __name__ == "__main__":
    main()
