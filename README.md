<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Truverion/.github/c2adb4bb4ab4314185fb13701be2771d1ad6f2c1/profile/assets/truverion-logo-dark.svg">
  <img src="assets/truverion-logo.svg" alt="Truverion" width="240">
</picture>

# Face Recognition SDK for Linux with Python and FastAPI

Compare two portraits offline with Truverion’s Linux SDK for 1:1 face verification. Use a selfie and a reference portrait to check whether the similarity score meets the configured matching rule.

Try a pair in Streamlit or send the images to the local FastAPI service. For a complete onboarding example, see [how to match a selfie to an ID portrait](https://docs.truverion.tech/build-a-workflow/match-a-selfie-to-an-id-portrait).

[Face Recognition SDK](https://truverion.tech/face-recognition-sdk/) · [Face Verification Lab](https://truverion.tech/face-verification-lab/) · [Linux Face Recognition API](https://docs.truverion.tech/face-biometrics/face-recognition-sdk/desktop-and-server/linux/api-reference)

## Download the demo

Demo downloads are available by request.

1. **[Request access](mailto:contact@truverion.tech?subject=Demo%20access%20request%20%E2%80%94%20Truverion-Face-Recognition-Demo.zip).** Include the email address associated with the Google account you’ll use to download the demo.
2. **[Download Truverion-Face-Recognition-Demo.zip](https://drive.google.com/file/d/1sd7iBvPSXI8rh76HvRJTJ7FPrYtl6djW/view?usp=sharing).** Once access is granted, sign in with that account, extract the ZIP, and follow the [setup instructions](#setup).

[Platform guide](https://docs.truverion.tech/face-biometrics/face-recognition-sdk/desktop-and-server/linux/sample-application) · [Requirements](#requirements) · [Setup](#setup) · [Walkthrough](#walkthrough) · [Support](#contact--support)

## Features

- 1:1 face verification and facial matching
- Face similarity scoring and match decisions
- Offline face recognition processing
- On-premises deployment
- Python integration
- Streamlit demonstration interface
- FastAPI REST endpoints
- Hardware-based offline license activation

## Requirements

- Ubuntu 22.04, sudo access for installation, and network access for system and Python packages.
- Matching native SDK files and a license valid for the target machine.

## Setup

### Add the native SDK

Extract the ZIP. Place the matching `engine/` and `dependency/` folders beside `run_all.sh`. Check that `engine/header.py`, `engine/bin/`, `dependency/openvino/`, and the Ubuntu-specific `libimutils` library are present.

### Install and activate

```bash
chmod +x install.sh run_all.sh
./install.sh
./run_all.sh --hwid
```

Run the installer as your regular user with sudo available. It creates a project-local `.venv`. Create that environment on the destination device if you move the demo to a new machine.

Use the hardware ID to request an offline license, then save the issued `license.txt` beside `run_all.sh`. Truverion provides offline licenses for Linux demos. `-h` is also accepted. Run `./run_all.sh --check-sdk` to verify loading and activation.

## Sample application

| Mode | Command | Open locally |
| --- | --- | --- |
| Streamlit | `./run_all.sh -s` | [localhost:8501](http://127.0.0.1:8501) |
| FastAPI | `./run_all.sh -f` | [localhost:8000/docs](http://127.0.0.1:8000/docs) |

Run `./run_all.sh` to start both services. The entry points are `streamlit/app.py` and `fastapi/app.py`.

Upload or capture two face images, then compare them. FastAPI provides `POST /api/compare_face` and `POST /api/compare_face_base64`.

### Walkthrough

For local testing, send `POST http://127.0.0.1:8000/api/compare_face`. Use this loopback address in place of `0.0.0.0` shown in Postman.

![Face comparison request and response in Postman](assets/postman-compare-face.webp)

![Streamlit image selection](assets/streamlit-image-selection.webp)

![Streamlit match result](assets/streamlit-match-result.webp)

## Troubleshooting

- **Python cannot start after moving the demo.** Move the copied `.venv` aside and run `./install.sh` in the extracted project on the destination machine.
- **SDK activation fails.** Confirm the license matches the target device and that `license.txt` is beside `run_all.sh`.
- **Native SDK fails to load.** If OpenVINO reports `file too short` or a library is missing, re-extract the matching SDK on Linux so symbolic links are preserved, then rerun the installer.

## Related Linux demos

Use [Face Liveness Detection](https://github.com/Truverion/Truverion-Face-Liveness-Detection-Demo) to check for presentation attacks before comparing two portraits. To search an enrolled gallery, see [1:N Face Identification](https://github.com/Truverion/Truverion-Face-Identification-Demo).

## Licensing and Evaluation

The Truverion Face Recognition SDK is available for evaluation and commercial deployment.

- 30-day free evaluation license
- Perpetual commercial license
- One-time payment
- Unlimited verification within licensed deployments
- No per-verification fees

[View Pricing and Licensing](https://truverion.tech/pricing/) · [Request a Free Trial](https://truverion.tech/contact-us/)

## Contact & Support

Contact us for SDK access, offline licensing, or Linux integration help.

<p>
  <img src="https://api.iconify.design/material-symbols/mail-rounded.svg?color=%23526473" width="16" height="16" alt="Email"> : <a href="mailto:contact@truverion.tech">contact@truverion.tech</a><br>
  <img src="https://api.iconify.design/logos/whatsapp-icon.svg" width="16" height="16" alt="WhatsApp"> : <a href="https://wa.me/17062541372">+1 (706) 254-1372</a><br>
  <img src="https://api.iconify.design/logos/telegram.svg" width="16" height="16" alt="Telegram"> : <a href="https://t.me/truverion">@truverion</a>
</p>

[Demo documentation](https://docs.truverion.tech/face-biometrics/face-recognition-sdk/desktop-and-server/linux/sample-application) · [Support request guide](https://docs.truverion.tech/resources-and-support/contact-and-support)

<p>
  <a href="https://truverion.tech"><img src="https://raw.githubusercontent.com/Truverion/.github/75998e612f209fe737915818ab7ba93ee8af9c24/profile/assets/contact/truverion-mark.svg" width="24" height="24" alt="Truverion website"></a>
  &emsp;
  <a href="https://www.linkedin.com/company/truverion"><img src="https://api.iconify.design/devicon/linkedin.svg" width="24" height="24" alt="Truverion on LinkedIn"></a>
  &emsp;
  <a href="https://www.facebook.com/truverion"><img src="https://api.iconify.design/logos/facebook.svg" width="24" height="24" alt="Truverion on Facebook"></a>
  &emsp;
  <a href="https://x.com/Truverion"><img src="https://api.iconify.design/fa6-brands/square-x-twitter.svg" width="24" height="24" alt="Truverion on X"></a>
</p>
