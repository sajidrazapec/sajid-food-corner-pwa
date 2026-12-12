# Deploy from your phone (GitHub mobile website or app)

You need: a GitHub account, a Google account, a Firebase project (free). All steps work in a phone browser.

## A. One-time setup (≈15 minutes)
1. **Create the repo** — open the template repo → **Use this template → Create a new repository** (Public; GitHub Pages is free for public repos). Name it e.g. `my-restaurant`.
2. **Turn on Pages** — repo → **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. **First deploy** — repo → **Actions → Deploy to GitHub Pages → Run workflow**. After ~2 minutes your demo site is live at `https://<user>.github.io/my-restaurant/`.
4. **Firebase (free)** — console.firebase.google.com → Add project → **Realtime Database → Create** (location nearest you) → **Authentication → Get started → enable Email/Password and Google**.
5. **Open the admin once** — `https://<user>.github.io/my-restaurant/admin` (demo PIN **2468**). Go to **Cloud**, paste Database URL + Web API key + your Google email, press Connect, copy the **security rules** shown and paste them in Firebase → Realtime Database → Rules → **Publish**.
6. **Google sign-in** — admin → **Team → Google sign-in**: enter your Google email and the OAuth *Web client ID* (Firebase → Authentication → Sign-in method → Google → Web SDK configuration). Then:
   - Firebase → Authentication → Settings → **Authorized domains** → add `<user>.github.io`
   - console.cloud.google.com → APIs & Services → Credentials → that Web client → **Authorized JavaScript origins** → add `https://<user>.github.io`
   - Tick **Production mode: Google sign-in only** and Save.
7. **Settings** — set your restaurant name, UPI ID, WhatsApp number, and **Customer website address** = `https://<user>.github.io/my-restaurant/`.
8. **Export your config** — admin → **Apps & Links → Backup → ⬇ Config for GitHub (restaurant.json)**.
9. **Commit it** — GitHub → your repo → `config/` → **Add file → Upload files** → choose `restaurant.json` → **Commit changes**. The pipeline runs automatically; in ~2 minutes the customer site and admin are live with your menu and branding, and the admin is Google-only.

## B. Everyday updates (menu, prices, offers)
- With cloud connected, **menu/price edits sync live** — no deploy needed.
- For design/text/settings changes: admin → export config → upload to `config/restaurant.json` → commit. Green tick in **Actions** = live.

## C. Check / roll back
- **Actions** tab shows each deploy (green = live, red = blocked before publishing, site stays on the previous good version).
- Roll back: **Actions → Deploy → re-run** an older green run, or revert the commit in GitHub.

## D. Custom domain (optional, ~₹700/yr)
Repo → Settings → Pages → Custom domain. Then update **Customer website address** and Firebase Authorized domains + OAuth origins to the new domain.

## E. Play Store app
Use the live customer URL in **pwabuilder.com** (see `config/assetlinks.template.json`). Put the generated file at `config/assetlinks.json`; the pipeline publishes it at `/.well-known/assetlinks.json`.

## Notifications on phones
New-order ring/voice (MX) and status ring/voice (CX) work while the app or page is open. Keep the counter phone's admin open with the screen on and volume up. (Alerts when the app is fully closed need a push server — not included to keep the system free.)
