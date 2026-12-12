# Architecture
```
Customers (phone)                              Owner / staff (phone)
   │  https://user.github.io/repo/                │  https://user.github.io/repo/admin  (Google sign-in)
   ▼                                              ▼
 index.html (customer app)  ◄── same repo ──►  admin.html (SFC_MODE=admin, noindex)
   │  REST (HTTPS)                                │  REST + Firebase Auth (Google ID token)
   └──────────────► Firebase Realtime Database ◄──┘
                     orders (private) · track (public status) · receipts (public by random id)
                     customers/<uid> · requests · config (public) · logs (owner only)
```
- **Static hosting only** (GitHub Pages): no servers to patch; all logic is in the browser; data and auth live in Firebase.
- **Build:** `scripts/build.mjs` bakes `config/restaurant.json` into the customer page (secrets removed) and into a separate admin page (PIN hashes removed, Google-only).
- **Privacy design:** `orders/$id` readable only by owner/the customer who placed it. Guests see only `track/<id>` (status, no personal data). Receipt links use unguessable random ids and contain items/totals only.
- **PWA:** `sw.js` is network-first; the build stamps its cache name with the commit SHA so every deploy refreshes clients.
- **Alerts:** WebAudio ringtones, SpeechSynthesis voice, Notification API; polling every 10–15 s while the app is open.
