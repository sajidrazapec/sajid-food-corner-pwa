# Restaurant website — installable app folder

Upload this whole folder to a free host (Netlify Drop, Cloudflare Pages, GitHub Pages).

- index.html        customer website (no admin link or admin code path shown to customers)
- admin.html        SEPARATE owner admin site (host on its own private address; never link it from the customer site)
- manifest.webmanifest / admin.webmanifest   app name, colours, icons — edit per restaurant
- sw.js             offline support (change V to force an update)
- icons/            app icons (replace with the restaurant's logo, same file names and sizes)
- extras/assetlinks.template.json   fill in and host at /.well-known/assetlinks.json for the Play Store app

Privacy page for Play Console: https://YOURSITE/#privacy
Full step-by-step guide: see the Play Store Launch & Selling Guide document.

## Admin security & roles (admin.html)
- Roles: Owner, Manager, Staff, Accountant (Team tab). Staff sign in with their own PIN; Owner PIN is set in Settings.
- Optional Google sign-in: Team tab -> owner Google email + OAuth Web client ID. Add the admin domain to Firebase Authorized domains and to the OAuth client's JavaScript origins. Then paste the refreshed rules (Cloud tab).
- Activity log (Activity tab), auto-logout on inactivity, 5-wrong-PIN lockout, split/cash/UPI/card payment records (Payments tab).
- Roles control the admin screens; real data protection is the Firebase rules, which allow only the owner + listed team emails to write.
