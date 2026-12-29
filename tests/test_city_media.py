import hashlib
import json
import os
import unittest
from pathlib import Path
from urllib.request import urlopen

BASE = Path(__file__).resolve().parents[1]
ALLOWED_LICENSES = {
    "CC BY 2.0", "CC BY 4.0", "CC BY-SA 2.0", "CC BY-SA 3.0",
    "CC BY-SA 4.0", "CC0", "Public domain", "GFDL 1.2",
}


class CityMediaTests(unittest.TestCase):
    def test_city_images_are_unique_local_and_attributed(self):
        manifest = json.loads((BASE / "frontend" / "assets" / "city-media.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(manifest), 12)
        hashes = set()
        for place_id, media in manifest.items():
            with self.subTest(place_id=place_id):
                self.assertTrue(media["alt"])
                self.assertTrue(media["source_url"].startswith("https://commons.wikimedia.org/wiki/File:"))
                self.assertIn(media["license"], ALLOWED_LICENSES)
                self.assertEqual(media["license"] == "Public domain", not bool(media["license_url"]))
                asset = BASE / "frontend" / "assets" / "cities" / Path(media["src"]).name
                self.assertTrue(asset.is_file())
                self.assertLess(asset.stat().st_size, 2_000_000)
                digest = hashlib.sha256(asset.read_bytes()).hexdigest()
                self.assertEqual(digest, media["sha256"])
                self.assertNotIn(digest, hashes, "Each city must use a distinct photograph.")
                hashes.add(digest)

    def test_photo_ui_exposes_source_credit_and_context_precision(self):
        js = (BASE / "frontend" / "atlas.js").read_text(encoding="utf-8")
        css = (BASE / "frontend" / "atlas.css").read_text(encoding="utf-8")
        self.assertIn("city-media.json", js)
        self.assertIn("atlas-city-image-attribution", js)
        self.assertIn("not an exact project site", js)
        self.assertIn(".atlas-city-image-card img", css)

    def test_live_server_serves_manifest_and_photos_with_image_mime_types(self):
        base = os.environ.get("TEST_BASE_URL", "http://127.0.0.1:8766")
        with urlopen(base + "/frontend/assets/city-media.json", timeout=10) as response:
            self.assertEqual(response.headers.get_content_type(), "application/json")
            self.assertEqual(len(json.loads(response.read().decode("utf-8"))), 27)
        with urlopen(base + "/frontend/assets/cities/mumbai.jpg", timeout=10) as response:
            self.assertEqual(response.headers.get_content_type(), "image/jpeg")
            self.assertTrue(response.read(3).startswith(b"\xff\xd8\xff"))


if __name__ == "__main__":
    unittest.main()


