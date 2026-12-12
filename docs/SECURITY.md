# Security
## Threat model & controls
| Risk | Control |
|---|---|
| Public admin page on GitHub Pages | Production build is **Google sign-in only**; allow-listed emails; no PIN hashes in the repo or page; `noindex`; Firebase rules are the real gate |
| Reading other customers' orders | Rules: `orders/$id` owner-or-own-uid only; guests use `track/` (status only) |
| Fake status edits | `track/` writable only by owner, or created once with status `New` |
| Open sign-up abuse | Customer accounts can only read/write their own `customers/<uid>`; orders validated by rules |
| Secrets in git | Build **fails** if admin secrets reach the customer page; export strips PIN hashes; never commit service-account keys |
| Stale/poisoned cache | SW cache version = commit SHA; network-first |
## Checklist before going live
- [ ] Production rules published (Admin → Cloud → copy rules) and tested in the Rules Playground
- [ ] Google sign-in enabled, `gOnly` on, authorized domains + OAuth origin set
- [ ] Repo: Settings → Branches → protect `main` (require PR + passing CI); enable Dependabot alerts and secret scanning
- [ ] Two owners on the Firebase project; billing alert set (free tier is plenty for a single restaurant)
## Limits (be honest with clients)
- Roles/PINs inside the admin hide screens; database permissions apply to every allow-listed email.
- Static hosting cannot send background push notifications when the app is closed.
