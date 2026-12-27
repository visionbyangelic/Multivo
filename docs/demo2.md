# My second Multivo demo (demo-2)

My first demo went down on 7 December 2026 — the Render workspace hit its
5 GB free bandwidth cap, and the free database is suspended with no free way
back (Render only offers paid restore, and it gets deleted after 27 December
unless upgraded). I cannot pay and I cannot wait until January, and the
presentation is this month, so I built a second demo alongside the first
one instead of replacing it. The first deployment is untouched: same code on
`main`, same Render service and database, still suspended, still mine to
decide about later.

## Where demo-2 lives

- **Server:** a second free Render workspace (Render allows up to five Hobby
  workspaces per account, each with its own 750 free instance hours and
  5 GB bandwidth a month), web service `multivo-demo2`, Docker, same
  `Dockerfile`. Public URL: https://multivo-demo2.onrender.com
- **Database:** Neon free Postgres, project `multivo`, database `multivo`
  (1 GB, no expiry date, wakes itself after sleeping). Fresh database —
  the old chat history could not be copied out of the suspended Render
  database, so my account and the seven AI test partners were recreated
  from scratch (see the seed script in my project notes).
- **Web app:** a second Vercel project `multivo-demo2` from this branch,
  root `web`. Public URL: https://multivo-demo2.vercel.app
- **Android app:** same code, but the default server address in
  `app/build.gradle.kts` points at the new server, so the APK needs a
  rebuild from this branch.

## What changed in this branch (and only this)

- `server/src/main/kotlin/com/example/Application.kt` — the new Vercel
  origin (`multivo-demo2.vercel.app`) added to the CORS allow-list, or
  the browser blocks the second app's calls. Nothing else on the server
  changed; the database address, secrets and translation key all come
  from environment variables.
- `web/app.js` — the default server address is now
  `https://multivo-demo2.onrender.com`.
- `app/build.gradle.kts` — same default server address, for the Android
  rebuild.

## Environment variables on the demo-2 server

- `DB_URL` — the Neon JDBC address (`jdbc:postgresql://…?sslmode=require`)
- `DB_USER`, `DB_PASSWORD` — from the Neon connection string
- `JWT_SECRET` — a fresh random secret, only for this deployment
- `DEEPL_API_KEY` — same free DeepL key as the first demo (translation)
- `MASTER_PASSWORD` — same presentation-only sign-in password as the
  first demo (comes out after the presentation)

## Notes

- The demo-2 database is fresh, so the seven AI test partners answer
  from the same watcher setup pointed at the new address, with its own
  account file — the first deployment's watcher and safety net are
  untouched and still point at the old address.
- The bandwidth lesson from the first demo stands: photos and voice
  notes are base64 inside message data, and any checker must fetch only
  the newest message per conversation (`limit=1`), never the last 20.
