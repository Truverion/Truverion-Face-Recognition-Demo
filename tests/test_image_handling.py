"""Regression checks for resolution-independent image handling."""
import io
import sys
import unittest
from pathlib import Path

from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from truverion_sdk.images import decode_image_bytes, normalized_preview, crop_face


class ImageHandlingTests(unittest.TestCase):
    def make_jpeg(self, size, color=(35, 90, 150), exif=None):
        image = Image.new('RGB', size, color)
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', exif=exif or Image.Exif())
        return buffer.getvalue()

    def test_mixed_resolutions_keep_original_dimensions(self):
        for width, height in [(320, 240), (1920, 1080), (720, 1280), (3000, 4000)]:
            decoded = decode_image_bytes(self.make_jpeg((width, height)))
            self.assertEqual(decoded.shape[:2], (height, width))

    def test_previews_have_identical_canvas_dimensions(self):
        for width, height in [(320, 240), (1920, 1080), (720, 1280), (3000, 4000)]:
            decoded = decode_image_bytes(self.make_jpeg((width, height)))
            rgb = decoded[:, :, ::-1]
            preview = normalized_preview(rgb)
            self.assertEqual(preview.shape, (675, 900, 3))

    def test_exif_orientation_is_applied(self):
        exif = Image.Exif()
        exif[274] = 6  # Rotate 90 degrees clockwise.
        decoded = decode_image_bytes(self.make_jpeg((40, 20), exif=exif))
        self.assertEqual(decoded.shape[:2], (40, 20))

    def test_small_sample_preview_is_scaled_up_to_fill_frame(self):
        source = np.full((100, 100, 3), (220, 30, 40), dtype=np.uint8)
        preview = normalized_preview(source, size=(900, 675))
        # A square source should fill the full 675px canvas height and occupy
        # most of the frame width, rather than remain a 100px thumbnail.
        matching = np.all(preview == (220, 30, 40), axis=2)
        self.assertGreater(int(matching.sum()), 400_000)
        self.assertEqual(preview.shape, (675, 900, 3))

    def test_preview_preserves_aspect_ratio_without_cropping(self):
        source = np.full((200, 100, 3), (20, 180, 90), dtype=np.uint8)
        preview = normalized_preview(source, size=(900, 675))
        matching = np.all(preview == (20, 180, 90), axis=2)
        ys, xs = np.where(matching)
        self.assertIn(xs.max() - xs.min() + 1, (337, 338))
        self.assertEqual(ys.max() - ys.min() + 1, 675)

    def test_face_crop_is_clipped_to_image_bounds(self):
        decoded = decode_image_bytes(self.make_jpeg((100, 80)))
        crop = crop_face(decoded[:, :, ::-1], [-20, -10, 60, 70])
        self.assertIsNotNone(crop)
        self.assertLessEqual(crop.shape[0], 80)
        self.assertLessEqual(crop.shape[1], 100)


if __name__ == '__main__':
    unittest.main()
