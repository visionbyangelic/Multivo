#!/usr/bin/env python3
"""Multivo demo-2: seed the fresh Neon database with the seven AI test partners.

Recreates the seven bots on the SECOND deployment (Render workspace 2,
server multivo-demo2, Neon database) after the first deployment's database
was lost to the Render suspension. The old chat history is gone; this
rebuilds the accounts, the first messages to Angelic, the contact requests
and the five seeded Moments, so the demo works the same way for the
presentation.

- Reads the bots' shared password from bot_accounts.json (the first
  deployment's file, read-only — all seven bots share one password there,
  and reusing it keeps the watcher knowledge the same).
- Angelic's account is NOT created here: she signs up herself in the app
  (her password stays hers). This script needs her user id on the new
  server — pass it as ANGELIC_ID, or write it to angelic_id_demo2.txt
  next to this file (fetch it with GET /users/me signed in as her, e.g.
  with the presentation master password).
- Server address comes from MULTIVO_BASE (default
  https://multivo-demo2.onrender.com).
- Moments reuse the five images in moment-images/ (converted to 800px
  JPEG q75, same as the first seeding).
- Writes bot_accounts_demo2.json (ids, tokens, conversation ids) — a
  separate file from bot_accounts.json, so the first deployment's watcher
  and safety net are untouched. Tokens are never printed.
- Only talks to the server over HTTPS (the app API). Never uses psql or
  direct database connections: this machine's egress proxy blocks direct
  database protocols.

Run from hidden_files/ with system python3 (PIL is needed for the
Moments conversion):  python3 seed_demo2.py
"""
import base64
import io
import json
import os
import sys
import time
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("MULTIVO_BASE", "https://multivo-demo2.onrender.com").rstrip("/")
ANGELIC_ID = os.environ.get("ANGELIC_ID") or (
    open(os.path.join(HERE, "angelic_id_demo2.txt")).read().strip()
    if os.path.exists(os.path.join(HERE, "angelic_id_demo2.txt")) else ""
)
ACCOUNTS = os.path.join(HERE, "bot_accounts.json")
OUT = os.path.join(HERE, "bot_accounts_demo2.json")
MOMENTS = os.path.join(HERE, "seeded_moments.json")
MOMENT_IMAGES = os.path.join(HERE, "moment-images")

BOTS = {
    "korean": {
        "fullName": "Kim Tae \U0001f1f0\U0001f1f7",
        "email": "korean@multivo.test",
        "preferredLanguage": "ko",
        "avatar": "https://multivo-web.vercel.app/avatars/korean.svg",
        "bio": "AI test partner \u2014 I reply in Korean. Not a real person.",
        "greeting": "\uc548\ub155 Angelic! \ub098\ub294 \uae40\ud0dc\uc57c, \ub124 \ud55c\uad6d\uc5b4 \ud14c\uc2a4\ud2b8 \ud30c\ud2b8\ub108\uc57c \U0001f60a "
                    "\ub2e4\ub978 \uc5b8\uc5b4\ub85c \ub9d0\ud574 \ubd10, \uc5b4\ub5bb \ubc88\uc5ed\ub418\ub294\uc9c0 \ubcf4\uc5ec\uc904\uac8c!",
    },
    "chinese": {
        "fullName": "Mr Chu \U0001f1e8\U0001f1f3",
        "email": "chinese@multivo.test",
        "preferredLanguage": "zh",
        "avatar": "https://multivo-web.vercel.app/avatars/chinese.svg",
        "bio": "AI test partner \u2014 I reply in Chinese. Not a real person.",
        "greeting": "\u4f60\u597d Angelic\uff01\u6211\u662f\u963f\u695a\uff0c\u4f60\u7684\u4e2d\u6587\u804a\u5929\u5c0f\u4f19\u4f34 \U0001f60a "
                    "\u7528\u522b\u7684\u8bed\u8a00\u8ddf\u6211\u8bf4\u53e5\u8bdd\uff0c\u770b\u770b\u5b83\u600e\u4e48\u7ffb\u8bd1\u7ed9\u6211\uff01",
    },
    "french": {
        "fullName": "Monsieur Laurent \U0001f1eb\U0001f1f7",
        "email": "french@multivo.test",
        "preferredLanguage": "fr",
        "avatar": "https://multivo-web.vercel.app/avatars/french.svg",
        "bio": "AI test partner \u2014 I reply in French. Not a real person.",
        "greeting": "Bonjour Angelic ! Je suis Monsieur Laurent, ton partenaire de test en fran\u00e7ais \U0001f60a "
                    "\u00c9cris-moi dans une autre langue et regarde comme \u00e7a se traduit pour moi !",
    },
    "english": {
        "fullName": "Sarima \U0001f1f3\U0001f1ec",
        "email": "english@multivo.test",
        "preferredLanguage": "en",
        "avatar": "https://multivo-web.vercel.app/avatars/english.svg",
        "bio": "AI test partner \u2014 I reply in English. Not a real person.",
        "greeting": "Hi Angelic! I'm Sarima, your English test partner \U0001f60a "
                    "Send me a message in another language and watch how it translates for me!",
    },
    "spanish": {
        "fullName": "Luc\u00eda \U0001f1ea\U0001f1f8",
        "email": "spanish@multivo.test",
        "preferredLanguage": "es",
        "avatar": "https://multivo-web.vercel.app/avatars/spanish.svg",
        "bio": "AI test partner \u2014 I reply in Spanish. Not a real person.",
        "greeting": "\u00a1Hola Angelic! Soy Luc\u00eda, tu compa\u00f1era de prueba en espa\u00f1ol \U0001f60a "
                    "Escr\u00edbeme en otro idioma y mira c\u00f3mo se traduce para m\u00ed.",
    },
    "japanese": {
        "fullName": "Yuki \U0001f1ef\U0001f1f5",
        "email": "japanese@multivo.test",
        "preferredLanguage": "ja",
        "avatar": "https://multivo-web.vercel.app/avatars/japanese.svg",
        "bio": "AI test partner \u2014 I reply in Japanese. Not a real person.",
        "greeting": "\u3053\u3093\u306b\u3061\u306f\u3001Angelic\uff01\u3086\u304d\u3067\u3059\u3001\u65e5\u672c\u8a9e\u306e\u30c6\u30b9\u30c8\u30d1\u30fc\u30c8\u30ca\u30fc\u3067\u3059 \U0001f60a "
                    "\u4ed6\u306e\u8a00\u8a9e\u3067\u30e1\u30c3\u30bb\u30fc\u30b8\u3092\u9001\u3063\u3066\u307f\u3066\u3001\u3069\u3046\u7ffb\u8a33\u3055\u308c\u308b\u304b\u898b\u3066\u307f\u3066\u306d\u3002",
    },
    "german": {
        "fullName": "Lukas \U0001f1e9\U0001f1ea",
        "email": "german@multivo.test",
        "preferredLanguage": "de",
        "avatar": "https://multivo-web.vercel.app/avatars/german.svg",
        "bio": "AI test partner \u2014 I reply in German. Not a real person.",
        "greeting": "Hallo Angelic! Ich bin Lukas, dein deutscher Testpartner \U0001f60a "
                    "Schreib mir in einer anderen Sprache und schau, wie es f\u00fcr mich \u00fcbersetzt wird!",
    },
}

# Moment image files, one per bot (same five as the first seeding).
MOMENT_FILES = {
    "korean": "media-generation-moment-korean-tteokbokki-0-7ab58bf6-8a4e-4edb-be6a-048f13e69b02.webp",
    "chinese": "media-generation-moment-chinese-dimsum-0-0a1e05be-9b85-4d18-8eca-a021ffdd0bdf.webp",
    "french": "media-generation-moment-french-cafe-0-bf9d58a8-c80b-4e35-b0bb-4cee3517ea6b.webp",
    "spanish": "media-generation-moment-spanish-paella-0-ac60e7f6-4303-4bc2-936d-19fe5c58b71e.webp",
    "japanese": "media-generation-moment-japanese-sakura-0-d6f796b4-c84c-404a-90ad-fcfe947aad71.webp",
}


def rest(method, path, token=None, body=None, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")
    except urllib.error.URLError as e:
        return 0, {"error": str(e)}


def warmup():
    for i in range(12):
        status, _ = rest("GET", "/health", timeout=90)
        if status == 200:
            print("server awake")
            return True
        print(f"warmup {i + 1}: status {status}, retrying...")
        time.sleep(10)
    return False


def login(username, password):
    status, resp = rest("POST", "/auth/login",
                        body={"identifier": username, "password": password})
    if status == 200 and resp.get("token"):
        return resp["token"]
    raise RuntimeError(f"login failed for {username}: {status} {resp}")


def jpeg_b64(path):
    from PIL import Image
    img = Image.open(path).convert("RGB")
    img.thumbnail((800, 800))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=75)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    if not ANGELIC_ID:
        print("ANGELIC_ID is missing: sign Angelic up in the demo-2 app first, "
              "then put her user id in angelic_id_demo2.txt or ANGELIC_ID.")
        sys.exit(2)
    # Shared bot password: from BOT_PASSWORD if set, else the local
    # bot_accounts.json from the first deployment, else generate one.
    # It is written only into the local output file, never committed.
    password = os.environ.get("BOT_PASSWORD", "")
    if not password and os.path.exists(ACCOUNTS):
        with open(ACCOUNTS) as f:
            old = json.load(f)
        password = old["chinese"]["password"]
    if not password:
        import secrets as _secrets
        password = _secrets.token_urlsafe(18)
    assert warmup(), "server did not wake up"

    state = {}
    if os.path.exists(OUT):
        with open(OUT) as f:
            state = json.load(f)

    for name, spec in BOTS.items():
        # Register, or log in if a previous run already created this bot.
        status, reg = rest("POST", "/auth/register", body={
            "username": name,
            "fullName": spec["fullName"],
            "email": spec["email"],
            "password": password,
            "preferredLanguage": spec["preferredLanguage"],
        })
        if status in (200, 201):
            bot_id = reg.get("id") or reg.get("user", {}).get("id")
            print(f"registered {name} ({spec['fullName']})")
        elif status == 409:
            token = login(name, password)
            _, me = rest("GET", "/users/me", token)
            bot_id = me.get("id")
            print(f"{name} already exists, logged in instead")
        else:
            raise RuntimeError(f"register failed for {name}: {status} {reg}")
        token = login(name, password)
        status, updated = rest("PUT", "/users/me", token, {
            "fullName": spec["fullName"],
            "bio": spec["bio"],
            "profilePicture": spec["avatar"],
            "preferredLanguage": spec["preferredLanguage"],
        })
        assert status == 200, f"profile failed for {name}: {status} {updated}"
        status, conv = rest("POST", "/conversations/private", token, {"userId": ANGELIC_ID})
        assert status in (200, 201), f"conversation failed for {name}: {status} {conv}"
        conv_id = conv.get("id") or conv.get("conversationId")
        status, msg = rest("POST", f"/conversations/{conv_id}/messages", token, {
            "text": spec["greeting"],
            "originalLanguage": spec["preferredLanguage"],
        })
        assert status in (200, 201), f"greeting failed for {name}: {status} {msg}"
        status, req = rest("POST", "/contacts/requests", token, {"receiverId": ANGELIC_ID})
        assert status in (200, 201), f"contact request failed for {name}: {status} {req}"
        state[name] = {
            "id": bot_id,
            "token": token,
            "password": password,
            "preferredLanguage": spec["preferredLanguage"],
            "fullName": spec["fullName"],
            "conversationId": conv_id,
            "lastMessageId": msg.get("id"),
        }
        print(f"seeded {name}: conv={conv_id}")

    # Moments: the same five, re-posted by their bots, if the local
    # captions and images are present. Skipped cleanly on a bare rebuild.
    moments = []
    if os.path.exists(MOMENTS):
        with open(MOMENTS) as f:
            moments = json.load(f)
    for m in moments:
        bot = m["bot"]
        if bot not in state or bot not in MOMENT_FILES:
            print(f"skipping moment for {bot} (no bot or no image)")
            continue
        token = login(bot, password)
        img_path = os.path.join(MOMENT_IMAGES, MOMENT_FILES[bot])
        if not os.path.exists(img_path):
            print(f"skipping moment for {bot} (image not present locally)")
            continue
        status, story = rest("POST", "/stories", token, {
            "caption": m["caption"],
            "imageData": jpeg_b64(img_path),
            "captionLanguage": BOTS[bot]["preferredLanguage"],
        })
        if status in (200, 201):
            print(f"moment posted for {bot}: {story.get('id')}")
        else:
            print(f"moment FAILED for {bot}: {status} {story}")

    with open(OUT, "w") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    print("bot_accounts_demo2.json written:", ", ".join(state))


if __name__ == "__main__":
    main()
