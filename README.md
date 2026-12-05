# Truverion Face Recognition SDK

**Linux developer demo for 1:1 face verification.** Compare a reference image with a second image and inspect the similarity score, match decision, and detected face in each image. Streamlit and FastAPI use the same native SDK.

[⬇️ Download Linux SDK engine](https://drive.google.com/file/d/1FfXKyQv11r0zkSz8gTsyf3C8sSrHcyPx/view?usp=sharing) · [📚 Developer documentation](https://docs.truverion.tech) · [✉️ SDK and licensing support](mailto:contact@truverion.tech)

[Quick start](#quick-start) · [API reference](#6-api-endpoints)

## Demo options

| Demo | Use it to | Local address |
| :--- | :--- | :--- |
| 🖥️ **Streamlit** | Upload two photos, use the camera, or choose samples. Review the match decision, score, and face boxes. | [localhost:8501](http://localhost:8501) |
| 🔌 **FastAPI + Postman** | Submit two files or Base64 images and inspect the JSON response. | [localhost:8000/docs](http://localhost:8000/docs) |

## Quick start

Clone the public demo repository and enter the project directory:

```bash
git clone https://github.com/Truverion/Truverion-Face-Recognition-Demo.git
cd Truverion-Face-Recognition-Demo
```

1. On Ubuntu 20.04 or 22.04, [download the Face Recognition SDK engine](https://drive.google.com/file/d/1FfXKyQv11r0zkSz8gTsyf3C8sSrHcyPx/view?usp=sharing) and extract it into the project root. Check the [required project paths](#1-platform-and-vendor-sdk).
2. Run the [installer](#2-install) and [configure your SDK license](#3-license-setup).
3. From the project root, choose a demo to run. Use `./run_all.sh` to start both.

   ```bash
   ./run_all.sh -s  # Streamlit
   ./run_all.sh -f  # FastAPI
   ```

## 1. Platform and vendor SDK

For Linux setup, allow Ubuntu 20.04 or 22.04, 8 CPU cores, 8 GB RAM and 8 GB disk. The documented face recognition SDK supports C++/Python, single-face detection and 512 Float32 feature extraction. That face-recognition SDK guide lists no liveness detection feature.

[Download the Face Recognition SDK engine archive](https://drive.google.com/file/d/1FfXKyQv11r0zkSz8gTsyf3C8sSrHcyPx/view?usp=sharing) from Google Drive and extract it into the project root. Confirm these paths exist:

```text
engine/header.py
engine/bin/
dependency/openvino/
```

For Ubuntu 22.04, include `dependency/libimutils.so_for_ubuntu22`. For Ubuntu 20.04, include `dependency/libimutils.so`.

## 2. Install

```bash
chmod +x install.sh run_all.sh
./install.sh
```

Run the installer from the extracted project folder after adding the vendor SDK. It checks the required SDK paths before asking for sudo. On Ubuntu 22.04 it runs the following system setup, then creates `.venv` and installs the Python requirements.

```bash
sudo apt-get update -y && sudo apt-get install -y python3 python3-pip python3-venv libcurl4-openssl-dev libssl-dev libtbb-dev
sudo cp -f dependency/libimutils.so_for_ubuntu22 /usr/lib/libimutils.so
sudo cp -rf dependency/openvino /usr/lib/
```

These commands are included in `./install.sh`. After it completes, configure your SDK license before starting either app.

## 3. License setup

Online license:

```bash
export FR_LICENSE_KEY="YOUR_AUTHORIZED_LICENSE_KEY"
```

Offline license: place your authorized `license.txt` in the project root. The license is not included in this archive. Do not commit or share license credentials.

## Demo walkthrough

### Streamlit

Choose a reference and comparison image. The demo accepts uploads, camera captures, and sample photos.

![Streamlit image selection with reference and comparison panels](assets/streamlit-image-selection.webp)

The example returns **Same person** with a similarity score of **0.8988** and a matching threshold of **0.67**. The result also shows the detected face in each image.

![Streamlit match result with similarity score and face detection boxes](assets/streamlit-match-result.webp)

### FastAPI with Postman

Import the [Postman collection](postman/Truverion-Face-Recognition.postman_collection.json) and set `baseUrl` to `http://127.0.0.1:8000`. Send `POST /api/compare_face` with two multipart file fields, `image1` and `image2`. The example shows an HTTP 200 response with a `SAME PERSON` decision.

![Postman multipart face comparison request and JSON response](assets/postman-compare-face.webp)

## 4. Run Streamlit

```bash
./run_all.sh -s
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501). Streamlit calls the shared SDK adapter directly and does not depend on FastAPI being running.

## 5. Run FastAPI

```bash
./run_all.sh -f
```

- Interactive docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Health: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

Run both applications in one terminal with `./run_all.sh`.

## 6. API endpoints

### `POST /api/compare_face`

Multipart form-data: `image1` (file), `image2` (file), and optional `threshold` (float 0–1, default 0.67).

```bash
curl -X POST http://127.0.0.1:8000/api/compare_face \
  -F "image1=@examples/1.jpg" \
  -F "image2=@examples/5.jpg" \
  -F "threshold=0.67"
```

### `POST /api/compare_face_base64`

JSON body (raw base64 or data URI accepted):

```json
{"image1":"BASE64_IMAGE_1","image2":"BASE64_IMAGE_2","threshold":0.67}
```

The response preserves the original Flask demo's `{status, data}` envelope and `image1`/`image2` detection and feature fields. Feature vectors remain JSON strings for compatibility. Additional `processing_time_ms` and `threshold` fields are included. Example scores and vectors are generated by the installed engine, not hardcoded.

## 7. Postman

Import `postman/Truverion-Face-Recognition.postman_collection.json`. Set `baseUrl` to `http://127.0.0.1:8000`; select two files for the multipart request.

## Project structure

```text
Truverion-Face-Recognition-Demo/
├── streamlit/                 # Streamlit demo UI
├── api/                       # FastAPI REST service
├── truverion_sdk/             # Shared SDK adapter and image helpers
├── examples/                  # Original ten example images
├── assets/                    # Truverion logo and browser icon
├── postman/                   # Postman collection
├── tests/                     # Image handling checks
├── engine/                    # Vendor SDK archive (install separately)
├── dependency/                # Vendor runtime libraries (install separately)
├── install.sh
├── requirements.txt
└── run_all.sh
```

## Streamlit interface

- Reference and comparison panels show upload and camera capture together.
- Sample photos remain available as clickable thumbnails.
- Selected image preview is on the left; filename, dimensions, size, format, and readiness are on the right.
- Small sample images are enlarged for display without changing the original image bytes used for recognition.
- The four SDK/runtime status cards share a consistent height and alignment.
- Camera image quality depends on the browser-selected camera and lighting. The app does not apply synthetic image enhancement to biometric inputs.

## 8. Design and implementation notes

- The new TRUVERION identity applies to the demo and API documentation. Required vendor attribution and SDK license terms must still be respected.
- Both applications use the same shared adapter in `truverion_sdk/runtime.py`.
- The two apps run as separate processes and initialize the native SDK separately.
- Uploaded API images are limited to 15 MB each; image decoding and threshold values are validated.
- Missing SDK files or failed activation are reported clearly. The interface can start without the SDK, but real recognition stays disabled until the SDK is installed and activated.
- Similarity is a model score, not a probability of identity. Choose thresholds using evaluation data representative of the intended use.
- Face templates are sensitive biometric data. Use consent, access controls, secure transport, and appropriate retention policies.
- This is not a liveness detection product; do not market or describe it as providing liveness detection.

## 9. Troubleshooting

**`ModuleNotFoundError: engine`** — Extract the vendor archive into the project root and verify `engine/header.py`.

**Native library / OpenVINO load error** — Verify `engine/bin` and `dependency/openvino` exist; rerun `./install.sh`; confirm `LD_LIBRARY_PATH` includes `/usr/lib/openvino`.

**Activation fails** — Ensure `FR_LICENSE_KEY` is set in the same terminal, or place the authorized `license.txt` at the project root. Check the machine hardware ID and license validity with the SDK provider.

**SDK unavailable in the UI or API** — Inspect the Streamlit setup expander or `GET /health`. The app shell is usable without the proprietary SDK, but actual comparison is intentionally unavailable.

## Example image gallery

The Streamlit comparison screen presents sample images as visual thumbnail cards:
- Reference image gallery: `examples/1.jpg` through `examples/5.jpg`.
- Comparison image gallery: `examples/6.jpg` through `examples/10.jpg`.

Choose a photo by clicking directly on its thumbnail; there is no separate “Use photo” button or filename dropdown. Each input panel supports three ways to provide an image: upload a local file, open the camera capture dialog, or click a sample thumbnail. Upload and camera actions are presented together in one compact input row. The camera is represented by a compact camera-icon button and opens a focused capture dialog only when selected, keeping the main selection panel uncluttered. Browser camera access normally requires localhost or an HTTPS deployment, plus permission from the user. The captured image follows the same comparison path as an uploaded file.

Images with different resolutions and aspect ratios are supported. The original pixel data and resolution are retained for recognition; only the on-screen preview is fitted proportionally into a consistent 4:3 display area. This avoids stretching or cropping source images and keeps both result panels aligned. EXIF orientation is applied during decoding so phone photos display in the expected orientation. Face bounding boxes are drawn against the original image coordinates before the display-only fit. Face crop thumbnails use a padded square preview.

[Truverion website](https://truverion.tech)
