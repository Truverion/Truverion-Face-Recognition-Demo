<img src="assets/truverion-logo.svg" alt="Truverion" width="240">

# Face Recognition for Linux

Compare two face images and review the similarity score and match decision.

## Download the demo

**[Truverion-Face-Recognition-Demo.zip](https://drive.google.com/file/d/1sd7iBvPSXI8rh76HvRJTJ7FPrYtl6djW/view?usp=sharing)**

Extract the ZIP and follow the setup steps below for Linux.

[Platform guide](https://docs.truverion.tech/face-biometrics/face-recognition-sdk/desktop-and-server/linux/sample-application) · [Requirements](#requirements) · [Setup](#setup) · [Walkthrough](#walkthrough) · [Support](#contact--support)

## Features

- Streamlit interface for trying the workflow with sample inputs.
- FastAPI service with interactive documentation and a health endpoint.
- Native SDK setup and hardware ID lookup for offline licensing.

## Requirements

- Ubuntu 22.04, sudo access for installation, and network access for system and Python packages.
- Matching native SDK files and a license valid for the target machine.

## Setup

### Add the native SDK

Extract the demo ZIP. From the extracted project folder, add the matching `engine/` and `dependency/` directories. `engine/header.py`, `engine/bin/`, `dependency/openvino/`, and the Ubuntu-specific `libimutils` file.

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

![Postman compare face](assets/postman-compare-face.webp)

![Streamlit image selection](assets/streamlit-image-selection.webp)

![Streamlit match result](assets/streamlit-match-result.webp)

## Troubleshooting

- **Python cannot start after moving the demo.** Move the copied `.venv` aside and run `./install.sh` in the extracted project on the destination machine.
- **SDK activation fails.** Confirm the license matches the target device and that `license.txt` is beside `run_all.sh`.
- **Native SDK fails to load.** If OpenVINO reports `file too short` or a library is missing, re-extract the matching SDK on Linux so symbolic links are preserved, then rerun the installer.

## Contact & Support

Contact us for SDK access, offline licensing, or Linux integration help.

<img src="https://raw.githubusercontent.com/Truverion/Truverion-Face-Android-Demo/e74c1b44a332b7e7c030c1c26a53f0254d658169/assets/contact/email.svg" width="18" height="18" alt="">&nbsp; **Email** [contact@truverion.tech](mailto:contact@truverion.tech)  
<img src="https://raw.githubusercontent.com/Truverion/Truverion-Face-Android-Demo/e74c1b44a332b7e7c030c1c26a53f0254d658169/assets/contact/whatsapp.svg" width="18" height="18" alt="">&nbsp; **WhatsApp** [+1 (706) 254-1372](https://wa.me/17062541372)  
<img src="https://raw.githubusercontent.com/Truverion/Truverion-Face-Android-Demo/e74c1b44a332b7e7c030c1c26a53f0254d658169/assets/contact/telegram.svg" width="18" height="18" alt="">&nbsp; **Telegram** [@truverion](https://t.me/truverion)

[Demo documentation](https://docs.truverion.tech/face-biometrics/face-recognition-sdk/desktop-and-server/linux/sample-application) · [Support request guide](https://docs.truverion.tech/resources-and-support/contact-and-support)

<img src="https://raw.githubusercontent.com/Truverion/Truverion-Face-Android-Demo/e74c1b44a332b7e7c030c1c26a53f0254d658169/assets/contact/website.svg" width="18" height="18" alt="">&nbsp; [Website](https://truverion.tech) · <img src="https://raw.githubusercontent.com/Truverion/Truverion-Face-Android-Demo/e74c1b44a332b7e7c030c1c26a53f0254d658169/assets/contact/linkedin.svg" width="18" height="18" alt="">&nbsp; [LinkedIn](https://www.linkedin.com/company/truverion) · <img src="https://raw.githubusercontent.com/Truverion/Truverion-Face-Android-Demo/e74c1b44a332b7e7c030c1c26a53f0254d658169/assets/contact/facebook.svg" width="18" height="18" alt="">&nbsp; [Facebook](https://www.facebook.com/share/1FbpXN8z6x/) · <img src="https://raw.githubusercontent.com/Truverion/Truverion-Face-Android-Demo/e74c1b44a332b7e7c030c1c26a53f0254d658169/assets/contact/x.svg" width="18" height="18" alt="">&nbsp; [X](https://x.com/Truverion)
