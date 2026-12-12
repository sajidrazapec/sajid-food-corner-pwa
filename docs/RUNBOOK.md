# Runbook
| Situation | Action |
|---|---|
| Deploy failed (red ✗ in Actions) | Open the run → read the failing step. `check.mjs` messages say exactly what to fix (e.g. missing Google client ID). The live site keeps the previous version. |
| Bad deploy went live | Actions → Deploy → re-run last green run, or `git revert <sha>` and push |
| Orders not arriving | Admin → Cloud shows Connected? Firebase rules published? Open the customer site in incognito and place a test order. Customer file must be the one built **after** Firebase was configured (config/restaurant.json committed) |
| Admin locked out | Add your Google email in `config/restaurant.json` → `s.ownerEmail`, commit. (Demo/emergency: set repo variable `ALLOW_PIN_ADMIN=1` to build PIN admin temporarily — remove afterwards) |
| Customer sees old version | Wait for the Pages deploy; pull-to-refresh once (service worker updates on next load) |
| Backup | Admin → Apps & Links → Backup (orders/menu/settings). Firebase: Realtime Database → Export JSON. |
| Rotate Firebase API key | Create a new web app key, update `config/restaurant.json`, commit; restrict the key to your domain in Google Cloud |
