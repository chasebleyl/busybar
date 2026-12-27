# BUSY Bar apps

A monorepo: one folder per app, each self-contained with its own README and tests. This repository is public, so never commit tokens, tenant or client IDs, calendar content, or employer details.

## Design rules

- The bar exists to cut down on notifications. Apps show alerts on the bar only and must not send Mac notifications. `busy-teams-meetings` is the one agreed exception, and only when the bar refuses the popup.

## The bar's API

Checked on firmware 1.6.2. Official docs: https://docs.busy.app/, and http://10.0.4.20/docs on a bar connected by USB.

- Over USB the API is `http://10.0.4.20/api` with no sign-in. Through BUSY's cloud it is `https://api.busy.app/busybar` with a bearer token that covers one bar.
- Some VPNs capture `10.0.4.x`, which breaks USB access. The cloud route keeps working.
- The cloud rejects Python's default User-Agent with a 403, so set your own.
- The front screen is 72x16 RGB. `GET /screen?display=0` returns its pixels as base64 BGR, which is useful for checking a layout.
- Draw text must be printable ASCII.
- An element id cannot be reused for a different element type.
- During a BUSY session every draw is refused with a 409, even at priority 100. Chimes still play.
- JavaScript apps on the bar run one at a time, and a BUSY session closes the running one.
