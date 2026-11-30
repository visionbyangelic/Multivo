# Multivo — chat in your language, read in theirs

Multivo is a multilingual chat app. You write in your language, and the
people you talk to read it in theirs. Every message is translated
automatically, with the original shown underneath, so one conversation can
run in two languages at once.

<video src="https://raw.githubusercontent.com/visionbyangelic/Multivo/main/docs/multivo-presentation-video.mp4" controls width="100%"></video>

## What it can do

- **Live translation** — 18 languages: English, French, Spanish, Portuguese,
  German, Italian, Dutch, Russian, Arabic, Turkish, Hindi, Chinese, Japanese,
  Korean, Swahili, Yoruba, Igbo and Hausa. You read everything in your
  language; they read it in theirs.
- **Voice notes, photos and stickers** — send a voice note (up to 60 seconds),
  a photo, or one of the animal stickers.
- **Moments** — photo updates with a caption, translated for everyone, gone
  after 24 hours.
- **Make it yours** — themes, chat wallpapers, and your own photos as your
  profile picture or a chat wallpaper.
- **Contacts and groups** — find people, send a request, chat one-to-one or
  in a group.
- **Read receipts, typing and online status** — live over WebSocket.
- **Two ways in** — the Android app, or the web app in a browser. Same
  account, same chats, same server.

## Screenshots

| | | |
|---|---|---|
| <img src="docs/screenshots/chat-translation.png" width="260"> | <img src="docs/screenshots/themes.png" width="260"> | <img src="docs/screenshots/stickers-wallpaper-voice.png" width="260"> |
| *A chat in two languages — English on top, Korean underneath* | *Themes change the whole app — this is Kakao yellow* | *Stickers, a photo wallpaper and a voice note in one chat* |
| <img src="docs/screenshots/find-people.png" width="260"> | <img src="docs/screenshots/personalize.png" width="260"> | |
| *Find people and add them* | *New accounts pick a theme and a picture straight away* | |

## Try it

- **Web app:** https://multivo-web.vercel.app — sign in or create an account,
  no install needed.
- **Website:** https://multivo-frontend.vercel.app

## How it works

One backend serves every client. The server is Kotlin with Ktor and
PostgreSQL; the Android app is Kotlin with Jetpack Compose; the web app is
plain HTML and JavaScript in `web/` — no build step, no Android Studio
needed. All three talk to the same server and the same database.

Translation is done on the server: DeepL (free key, no billing needed) when
it is set, Google Translate as a fallback. Messages travel live over
WebSocket, and every message is stored with its translations, so each person
always reads the chat in their own language.

## 1. Prepare the database (once)

Install PostgreSQL 14+ and create a database named `multivo` — not `mulivo_db`:

```sql
CREATE DATABASE multivo;
```

The server's default `DB_URL` is `jdbc:postgresql://localhost:5432/multivo`, so it
connects to this exact database name. If a database called `mulivo_db` exists,
delete it or leave it unused — Multivo never reads it.

Tables are created automatically on first start (Flyway migrations in
`server/src/main/resources/db/migration`).

## 2. Start the server

Set these environment variables (Android Studio: Run > Edit Configurations > Environment variables,
or in a terminal before running Gradle):

| Variable                   | Example / default                                 |
|----------------------------|---------------------------------------------------|
| `DB_URL`                   | `jdbc:postgresql://localhost:5432/multivo`        |
| `DB_USER`                  | `postgres`                                        |
| `DB_PASSWORD`              | `postgres`                                        |
| `JWT_SECRET`               | any long random text (required for real use)      |
| `GOOGLE_TRANSLATE_API_KEY` | optional – needs a Google billing account        |
| `DEEPL_API_KEY`            | optional – DeepL free key, no billing needed;     |
|                            | when set, DeepL translates instead of Google      |
| `PORT`                     | `8080`                                            |

```bash
./gradlew :server:run          # Windows: gradlew.bat :server:run
```

Check it: open http://localhost:8080/health -> `{"status":"ok","database":"connected",...}`

## 3. Run the Android app

1. Open this folder in Android Studio (File > Open) and let Gradle sync.
2. Start an emulator and press Run on **app**.
3. The app talks to the server set in `app/build.gradle.kts` (`DEFAULT_SERVER_URL`).
   The default `http://10.0.2.2:8080` is your computer as seen from the emulator.
   For a real phone, change it to `http://YOUR-COMPUTER-IP:8080` (same Wi-Fi) or your
   online server address, then run the app again. There is no server box in the app.
4. The app opens on **Sign in**; **Create an account** opens a separate page. New
   accounts read messages in the phone's language automatically (changeable there
   or later in Profile).

Every screen has `@Preview`s – open any `*Screen.kt` file and use the Split/Design view.

## 4. iOS / web version

There is an iPhone-usable version of the same app in `web/` — no Android
Studio, Mac or Xcode needed, no build step. It is a mobile web app
(`index.html` + `app.js`) that talks to the same Ktor server and the same
`multivo` database as the Android app: same sign-in, chats, contacts,
groups, notifications and profile, with live messages over WebSocket.
Open the hosted `web/` link on an iPhone and sign in or create an account —
it connects to the live server straight away. Share → Add to Home Screen
puts it on the home screen like an app. See `web/README.md` for the details.

## 5. Tests

```bash
./gradlew :server:test                 # 9 API tests (starts an embedded PostgreSQL automatically)
./gradlew :app:testDebugUnitTest       # logic, networking and screen tests (no emulator needed)
./gradlew :app:recordRoborazziDebug    # saves screen images to app/build/outputs/roborazzi
```

Server tests use an embedded PostgreSQL by default. To use your own instead, set
`TEST_DB_URL`, `TEST_DB_USER`, `TEST_DB_PASSWORD` (that database is wiped on every run).

Optional end-to-end check of the app's networking against a running server:

```bash
MULTIVO_LIVE_URL=http://localhost:8080 ./gradlew :app:testDebugUnitTest --tests '*LiveServerTest*'
```

## API overview

| Method | Path | Notes |
|---|---|---|
| GET | `/health`, `/languages` | public |
| POST | `/auth/register`, `/auth/login` | returns `{ token, user }` |
| GET/PUT | `/users/me` | profile and preferred language |
| GET | `/users/search?q=` | includes relationship (contact / request_sent / ...) |
| GET/POST | `/contacts/requests`, `/contacts/requests/{id}/accept`, `/reject` | contact requests |
| GET/DELETE | `/contacts`, `/contacts/{id}` | contacts |
| GET | `/conversations`, `/conversations/{id}` | participants, last message, unread count |
| POST | `/conversations/private`, `/conversations/groups` | start chats |
| GET/POST | `/conversations/{id}/messages` | history (with *your* translation, and `readBy`) / send — text, or `audioData` / `imageData` (base64) / `stickerId` |
| POST | `/conversations/{id}/read` | clear unread |
| POST | `/conversations/{id}/clear` | clear chat for me only — hides every message so far from my view; the other people keep theirs, new messages still arrive |
| GET/POST/DELETE | `/stories/feed`, `/stories`, `/stories/{id}` | Moments — a caption and/or photo in your language, gone after 24h |
| GET/POST | `/notifications`, `/notifications/read-all` | notifications |
| WS | `/ws?token=JWT` | live `new_message`, `typing_*`, `user_online/offline`, `notification` |

All authenticated routes need `Authorization: Bearer <token>`.

## Tech

Kotlin 2.2.0 · Ktor 3.3.3 · Jetpack Compose · PostgreSQL 14+ · Flyway · DeepL
