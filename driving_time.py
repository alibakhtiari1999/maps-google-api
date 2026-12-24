"""Estimate the A → B driving time with Google Routes API."""

import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = "https://routes.googleapis.com/directions/v2:computeRoutes"
A = (35.82823542599589, 51.426694619360816)
B = (35.70788400716236, 51.344354423942775)


def waypoint(coords):
    latitude, longitude = coords
    return {"location": {"latLng": {"latitude": latitude, "longitude": longitude}}}


def compute_route(api_key, origin=A, destination=B):
    request = Request(
        URL,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": "routes.duration,routes.distanceMeters",
        },
        data=json.dumps({
            "origin": waypoint(origin),
            "destination": waypoint(destination),
            "travelMode": "DRIVE",
            "routingPreference": "TRAFFIC_UNAWARE",
        }).encode("utf-8"),
    )
    try:
        with urlopen(request, timeout=20) as response:
            result = json.load(response)
    except HTTPError as exc:
        status = ""
        try:
            status = json.load(exc).get("error", {}).get("status", "")
        except (ValueError, AttributeError):
            pass
        finally:
            exc.close()
        # Only show recognized statuses. Never print the request or key.
        known = {"INVALID_ARGUMENT", "PERMISSION_DENIED", "RESOURCE_EXHAUSTED", "UNAUTHENTICATED"}
        suffix = f" ({status})" if status in known else ""
        hint = ""
        if exc.code in (401, 403):
            hint = " Check your API key, key restrictions, API enablement, and billing."
        elif exc.code == 429:
            hint = " Check your project quota."
        raise RuntimeError(f"Google Routes API returned HTTP {exc.code}{suffix}.{hint}") from None
    except (URLError, TimeoutError) as exc:
        raise RuntimeError("Could not connect to Google Routes API or the request timed out.") from exc

    routes = result.get("routes", [])
    if not routes:
        raise RuntimeError("Google returned no driving route for A → B.")
    try:
        seconds = float(routes[0]["duration"].removesuffix("s"))
        return seconds / 60, routes[0]["distanceMeters"] / 1000
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise RuntimeError("Google returned an unexpected route format.") from exc


def main():
    api_key = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
    if not api_key:
        print("Set GOOGLE_MAPS_API_KEY before running this script.", file=sys.stderr)
        return 1
    try:
        minutes, km = compute_route(api_key)
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"A → B: {minutes:.1f} minutes, {km:.2f} km (Google Maps, live traffic excluded)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
