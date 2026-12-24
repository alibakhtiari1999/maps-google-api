import io
import json
import os
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

import driving_time


class RoutingTests(unittest.TestCase):
    @patch("driving_time.urlopen")
    def test_request_and_result(self, urlopen):
        urlopen.return_value.__enter__.return_value = io.BytesIO(
            b'{"routes":[{"duration":"1500s","distanceMeters":18250}]}'
        )
        self.assertEqual(driving_time.compute_route("mock-key"), (25.0, 18.25))
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "https://routes.googleapis.com/directions/v2:computeRoutes")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("X-goog-fieldmask"), "routes.duration,routes.distanceMeters")
        body = json.loads(request.data)
        self.assertEqual(body["travelMode"], "DRIVE")
        self.assertEqual(body["routingPreference"], "TRAFFIC_UNAWARE")
        self.assertEqual(body["origin"]["location"]["latLng"], {
            "latitude": 35.82823542599589, "longitude": 51.426694619360816,
        })
        self.assertEqual(body["destination"]["location"]["latLng"], {
            "latitude": 35.70788400716236, "longitude": 51.344354423942775,
        })

    @patch("driving_time.urlopen")
    def test_no_route(self, urlopen):
        urlopen.return_value.__enter__.return_value = io.BytesIO(b'{"routes":[]}')
        with self.assertRaisesRegex(RuntimeError, "no driving route"):
            driving_time.compute_route("mock-key")

    @patch.dict(os.environ, {}, clear=True)
    @patch("driving_time.urlopen")
    def test_missing_key(self, urlopen):
        with redirect_stderr(io.StringIO()) as stderr:
            self.assertEqual(driving_time.main(), 1)
        self.assertIn("GOOGLE_MAPS_API_KEY", stderr.getvalue())
        urlopen.assert_not_called()
