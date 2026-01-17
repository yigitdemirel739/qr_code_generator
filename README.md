# Telegram QR Code Generator Bot

A lightweight Python-based Telegram bot that listens to incoming messages, detects URLs in text or captions, automatically generates QR codes, and sends them back as images.

The bot uses long polling via the Telegram Bot API and works in private chats, groups, or channels (with optional chat ID restriction).

---

## Features

- Detects URLs in:
  - Text messages
  - Captions (photos, documents, etc.)
- Automatically generates QR codes from detected links
- Sends QR codes back as PNG images
- Supports `http`, `https`, and `www.` links
- Long polling using `getUpdates`
- Optional chat ID restriction for security
- Lightweight and dependency-minimal

---

## Requirements

- Python 3.9+
- Telegram Bot Token

### Python Libraries
```bash
pip install requests qrcode[pil]

BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
ALLOWED_CHAT_ID = "YOUR_CHAT_ID"  # Optional

https://example.com
