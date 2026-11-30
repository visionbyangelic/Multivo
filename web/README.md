# Multivo — iOS / web version

The same Multivo as the Android app, as a web app for iPhone. No Android
Studio, no Mac, no Xcode, no build step, no app-store install: it is one
page (`index.html` + `app.js`) that talks to the same Ktor server and the
same PostgreSQL database (`multivo`) as the Android app.

## Open it on iPhone

1. Host this folder somewhere your phone can reach it — the live site is
   https://multivo-web.vercel.app (Vercel). (Opening the file directly
   does not work: the page fetches the live server, so it needs
   `http(s)://`.)
2. Open the link on your iPhone.
3. Tap Share → **Add to Home Screen**. Multivo then sits on your Home
   Screen and opens full-screen, like an app.

## Use it — live from the moment it opens

There is no demo mode and no server screen any more. The app always
talks to the live server, `https://multivo.onrender.com` — the same
address the Android app uses — and connects the moment the site loads:

- **Wake on load.** The server is on Render's free tier, so it sleeps
  after 15 minutes idle and takes about a minute to wake. The app pings
  it the moment the site loads, so by the time you have typed your
  password it is usually up. While it is still waking, the sign-in
  screen says so honestly ("Starting the server… it takes about a
  minute when it has been asleep."). If sign-in fails because the
  server is still asleep, the reason stays on the sign-in screen —
  wait a moment and try again.
- **Sign in first.** A new visitor sees Multivo and the regular
  sign-in screen (or create an account). A saved session resumes
  straight into the live app. Signing out returns to the sign-in
  screen, never to a demo.
- **Make it yours (after sign-up only).** A brand-new account gets one
  screen to pick a theme and a profile picture, so new users get a feel
  of those features even if they never find them in Profile later.
  **Skip for now** keeps the defaults (Plum dark, no picture). It never
  shows after sign-in, and never again afterwards.
- **Find a friend.** Contacts opens with Angelic herself at the top —
  she runs Multivo — so anyone opening the app can find her, add her
  and message her. The normal "Find people" search below it works for
  anyone else, exactly as before.
- Then Chats, Contacts, Alerts and Profile work the same as on
  Android: messages are translated into your language, typing and
  online status arrive live over WebSocket.

## Live translation, honestly

The live server translates with DeepL's free API key (`DEEPL_API_KEY` is
set on Render; the free Developer plan, no billing account), so a live
message in Chinese, French or Korean arrives translated for the reader.
Google's key is still supported as a fallback if DeepL's is ever removed.
If neither key is set, the app translates in the browser with MyMemory's
free service (no sign-up, short chat messages only). A message the server
already translated is never
re-translated, and if the free service is out of its daily quota the
message just shows in its original language. The proper Google key is
still the follow-up for the real product.

## AI test partners (live server)

Seven test accounts live on the server so the app can be tried out with
nobody else online. Each is named by its language, with its flag, a cute
picture, and a bio saying it is an AI test partner — they are stand-ins,
not real people. They answer in their own language and the app
translates for you.

- `Kim Tae 🇰🇷` (`@korean`, bunny picture, reads Korean)
- `Mr Chu 🇨🇳` (`@chinese`, panda picture, reads Chinese)
- `Monsieur Laurent 🇫🇷` (`@french`, cat in a beret, reads French)
- `Sarima 🇳🇬` (`@english`, lion cub picture, reads English)
- `Lucía 🇪🇸` (`@spanish`, reads Spanish)
- `Yuki 🇯🇵` (`@japanese`, reads Japanese)
- `Lukas 🇩🇪` (`@german`, reads German)

Their pictures live in `avatars/` — generated images, shrunk and wrapped
in SVG so they can be pushed to GitHub as text files. The originals are
kept outside the repo. The chat list shows their pictures: the server's
conversation participants now carry `profilePicture` (server change,
27 Nov 2026), and the app also fetches a contact's public profile once
as a fallback, so a picture shows even before that server build ships.

## Themes

Profile → Theme. Plum dark is the default; KakaoTalk yellow, LINE green
and the other designed themes are the other choices. The choice is saved
on the phone (localStorage) and applied on every start.

## Files

- `index.html` — the page (inline CSS in KakaoTalk style, iOS meta tags, bottom tab bar)
- `app.js` — all the logic: live boot and server wake-up, auth, the
  post-sign-up personalize screen, chats, live WebSocket, contacts,
  groups, notifications, profile, themes, free in-browser translation
  fallback
- `manifest.json`, `icon.svg` — Home Screen name, colours and icon
- `avatars/` — cute pictures for the AI test partners and for Angelic
  (`angelic.svg`)
