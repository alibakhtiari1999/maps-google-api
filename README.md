# Tehran A → B drive estimate

This script sends a single Google Routes API request for:

- A (origin): `35.82823542599589, 51.426694619360816`
- B (destination): `35.70788400716236, 51.344354423942775`

It prints the estimated minutes and road distance. `TRAFFIC_UNAWARE` excludes live traffic, but the estimate is not necessarily a free-flow travel time.

## Setup

1. In Google Cloud, create or select a project and link an active billing account.
2. [Enable the Routes API](https://console.cloud.google.com/apis/library/routes.googleapis.com) for that project.
3. In **APIs & Services → Credentials**, create a key restricted to the Routes API. If you have a stable public server IP, also restrict the key to that IP. Keep the key out of this directory and out of chat.
4. Install Python 3.9 or later and open a terminal in this directory. No packages are required.

macOS / Linux (enter your API key at the hidden prompt):

```bash
read -rs -p 'Google Maps API key: ' GOOGLE_MAPS_API_KEY; echo
export GOOGLE_MAPS_API_KEY
python3 driving_time.py
unset GOOGLE_MAPS_API_KEY
```

The above shell commands use Bash. If your terminal uses zsh (the macOS default) or another shell, run `bash` first.

Windows PowerShell (PowerShell 7+):

```powershell
$env:GOOGLE_MAPS_API_KEY = Read-Host 'Google Maps API key' -MaskInput
py driving_time.py
Remove-Item Env:GOOGLE_MAPS_API_KEY
```

If `py` is unavailable, use `python`.

## Billing and tests

A successful basic request uses Compute Routes Essentials. Billing must be linked even within the monthly free allowance. See [Google's pricing](https://developers.google.com/maps/billing-and-pricing/pricing).

Run `python3 -m unittest -v` (or `py -m unittest -v`) to test locally. Tests mock Google; they do not use credentials, incur charges, or verify that a live route is available.
