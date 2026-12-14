# clappycat.com static site

Static files for the Clappy Cat website (hosting: Porkbun).

## Files
- index.html: landing page
- privacy/index.html: served at clappycat.com/privacy
- support/index.html: served at clappycat.com/support
- privacy.html, support.html: copies in case the host does not serve directory indexes
- style.css: shared stylesheet (system fonts only, no external assets or trackers)
- app-ads.txt.TEMPLATE: template for the AdMob app-ads.txt file (see below)

## app-ads.txt
Do NOT upload app-ads.txt.TEMPLATE.

To create the live file:
1. Get the game's AdMob app ID from the AdMob account (format ca-app-pub-XXXXXXXXXXXXXXXX~NNNNNNNNNN).
2. Take the publisher ID part, which is "pub-" followed by the 16 digits before the "~".
3. Copy app-ads.txt.TEMPLATE to app-ads.txt and replace pub-XXXXXXXXXXXXXXXX with that real publisher ID.
4. Upload app-ads.txt to the site root so it is served at https://clappycat.com/app-ads.txt.

The final line looks like: google.com, pub-<16 digits>, DIRECT, f08c47fec0942fa0

## Status
The privacy and support pages contain the FINAL text: the privacy policy (last updated
December 14, 2026) and the support page FAQ. No draft notes remain.

Still pending before publishing: create the live app-ads.txt with the real AdMob publisher ID (see above).
