import base64
import binascii
import io

import cv2
import numpy as np
from PIL import Image, ImageOps


def decode_image_bytes(data: bytes):
    """Decode an image while respecting EXIF orientation; preserve source resolution."""
    if not data:
        raise ValueError('The uploaded image is empty.')
    try:
        with Image.open(io.BytesIO(data)) as source:
            image = ImageOps.exif_transpose(source).convert('RGB')
            rgb = np.asarray(image)
    except Exception as exc:
        raise ValueError('The uploaded file is not a supported image.') from exc
    if rgb.size == 0:
        raise ValueError('The uploaded file is not a supported image.')
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def decode_base64_image(value: str):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Base64 image data is required.')
    raw = value.strip()
    if raw.startswith('data:') and ',' in raw:
        raw = raw.split(',', 1)[1]
    try:
        data = base64.b64decode(raw, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError('Image data must be valid base64.') from exc
    return decode_image_bytes(data)


def vendor_compatible_payload(result):
    images = [{}, {}]
    boxes = result.get('face_bboxes')
    features = result.get('face_features')
    if boxes is not None:
        for i, box in enumerate(boxes[:2]):
            x1, y1, x2, y2 = box
            images[i]['detection'] = {
                'x': int(x1), 'y': int(y1),
                'width': max(0, int(x2 - x1 + 1)),
                'height': max(0, int(y2 - y1 + 1)),
            }
    if features is not None:
        import json
        for i, feature in enumerate(features[:2]):
            if feature is not None:
                images[i]['feature'] = json.dumps(feature, separators=(',', ':'))
    data = {
        'result': result['result'], 'image1': images[0], 'image2': images[1],
        'processing_time_ms': result['processing_time_ms'],
        'threshold': result['threshold'],
    }
    if result.get('similarity') is not None:
        data['similarity'] = result['similarity']
    return {'status': 'ok', 'data': data}


def draw_bbox(image_rgb, bbox):
    if bbox is None:
        return image_rgb
    image = image_rgb.copy()
    h, w = image.shape[:2]
    x1, y1, x2, y2 = [int(round(float(v))) for v in bbox]
    x1, x2 = max(0, min(w - 1, x1)), max(0, min(w - 1, x2))
    y1, y2 = max(0, min(h - 1, y1)), max(0, min(h - 1, y2))
    cv2.rectangle(image, (x1, y1), (x2, y2), (39, 117, 232), 3)
    return image


def crop_face(image_rgb, bbox, padding=0.22):
    """Return a padded face crop, safely clipped to the original image."""
    if bbox is None:
        return None
    h, w = image_rgb.shape[:2]
    x1, y1, x2, y2 = [int(round(float(v))) for v in bbox]
    bw, bh = max(1, x2 - x1), max(1, y2 - y1)
    px, py = int(bw * padding), int(bh * padding)
    x1, x2 = max(0, x1 - px), min(w, x2 + px)
    y1, y2 = max(0, y1 - py), min(h, y2 + py)
    return image_rgb[y1:y2, x1:x2].copy() if x2 > x1 and y2 > y1 else None


def normalized_preview(image_rgb, bbox=None, size=(900, 675)):
    """Fit and scale any aspect ratio into a fixed canvas without crop/stretch.

    This is a display-only transformation. Callers must keep the original image
    bytes/matrix for SDK comparison. Unlike Image.thumbnail(), this also scales
    small sample images up so a 300x300 photo does not appear as a tiny postage
    stamp inside a large preview canvas.
    """
    if image_rgb is None or image_rgb.size == 0:
        raise ValueError('Cannot preview an empty image.')
    if len(size) != 2 or min(size) <= 0:
        raise ValueError('Preview size must contain two positive dimensions.')
    image = Image.fromarray(draw_bbox(image_rgb, bbox) if bbox is not None else image_rgb)
    canvas = Image.new('RGB', size, '#E3EEE9')
    scale = min(size[0] / image.width, size[1] / image.height)
    target = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    image = image.resize(target, Image.Resampling.LANCZOS)
    x = (size[0] - image.width) // 2
    y = (size[1] - image.height) // 2
    canvas.paste(image, (x, y))
    return np.asarray(canvas)
