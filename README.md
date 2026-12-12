# Restaurant Platform — customer website + separate admin, deployed with GitHub Actions

Zero-dependency restaurant ordering system for phones, built and published automatically to **GitHub Pages**.

| | URL (after deploy) |
|---|---|
| Customer app (CX) | `https://<user>.github.io/<repo>/` |
| Merchant admin (MX) | `https://<user>.github.io/<repo>/admin` (separate page, Google sign-in only, `noindex`) |

## Features
- Amazon-style checkout: **Address → Payment (UPI: Paytm / Google Pay / PhonePe, or cash) → Confirm order** with full price breakdown
- Customer accounts by mobile number, saved address, order history, live order tracking, PDF/receipt links on WhatsApp
- Admin: live orders, POS, split payments (cash/UPI/card), roles (Owner/Manager/Staff/Accountant), activity log, reports, menu & offers
- **Alerts:** MX popup + ringtone + spoken customer name/order for each new order; CX popup + ringtone + voice on every status change; choose ringtones in Settings
- GST on/off, CGST/SGST, installable PWA (Play Store via PWABuilder)

## DevOps pipeline
```
 phone/PC edit ──► GitHub (main) ──► Actions: build ► validate ► e2e tests ► deploy ► health-check ──► Pages
                    PR / branch ────► Actions: build ► validate ► e2e tests (+ Lighthouse)
```
| File | Purpose |
|---|---|
| `src/` | App source (single HTML app, service worker, manifests, icons) |
| `config/restaurant.json` | **Your restaurant's data** (menu, settings, Firebase, Google login) — config as code |
| `scripts/build.mjs` | Bakes config into `dist/` (customer + admin), stamps cache version, strips secrets |
| `scripts/check.mjs` | Fails the build on syntax errors, leaked admin secrets, missing assets |
| `tests/` | End-to-end tests (Playwright + mock Firebase) |
| `.github/workflows/` | `ci.yml`, `deploy.yml`, `release.yml` |
| `Dockerfile`, `deploy/nginx.conf` | Optional hardened nginx container (security headers) |

## Quick start (laptop)
```bash
node scripts/build.mjs && node scripts/check.mjs     # build + validate
node scripts/serve.mjs 8080                          # http://localhost:8080  (admin: /admin)
pip install playwright && playwright install chromium && python3 tests/run_all.py
```
Demo build (no `config/restaurant.json`) allows PIN `2468` on the admin; **production builds require Google sign-in** (see docs/SECURITY.md).

## Do everything from a phone
Read **[docs/MOBILE-GITHUB-GUIDE.md](docs/MOBILE-GITHUB-GUIDE.md)**.

Other docs: [ARCHITECTURE](docs/ARCHITECTURE.md) · [SECURITY](docs/SECURITY.md) · [RUNBOOK](docs/RUNBOOK.md)
