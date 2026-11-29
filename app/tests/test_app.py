import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from src.main import app


class DeviceTests(unittest.TestCase):
    def test_valid_configuration(self):
        with patch.dict("os.environ", {"DEVICE_MODE": "validate", "DB_PASSWORD": "test"}):
            with TestClient(app) as client:
                self.assertEqual(client.get("/health/ready").status_code, 200)
                device = {"name": "hall", "type": "sensor"}
                response = client.post("/devices/validate", json=device)
                self.assertTrue(response.json()["valid"])
                self.assertEqual(client.post("/devices/validate", json={}).status_code, 422)
                self.assertEqual(client.get("/release").json()["app"], "alerts")

    def test_missing_secret(self):
        with patch.dict("os.environ", {"DEVICE_MODE": "validate", "DB_PASSWORD": ""}):
            with TestClient(app) as client:
                self.assertEqual(client.get("/health/live").status_code, 200)
                self.assertEqual(client.get("/health/ready").status_code, 503)
