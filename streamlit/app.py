from pathlib import Path
import io,json,sys,base64,html
import cv2,numpy as np,streamlit as st
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from truverion_sdk.images import crop_face,normalized_preview
from truverion_sdk.runtime import activation_status,compare_images,import_error
st.set_page_config(page_title='Truverion | Face Recognition Studio',page_icon=str(ROOT / 'assets/truverion-icon.png'),layout='wide',initial_sidebar_state='collapsed')
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400..800&display=swap');
/* Hide Streamlit's Deploy control across Streamlit versions. */
[data-testid="stAppDeployButton"],
[data-testid="stAppDeployButton"] *,
.stDeployButton,
header [data-testid="stToolbar"] [data-testid="stAppDeployButton"],
header [data-testid="stToolbar"] button[title*="Deploy"],
header [data-testid="stToolbar"] button[aria-label*="Deploy"] {
    display: none !important;
    visibility: hidden !important;
    width: 0 !important;
    height: 0 !important;
    pointer-events: none !important;
}
/* Remove Streamlit's fixed top header completely. Its translucent layer can
   sit over the first row of the custom brand bar and wash out the logo. */
header[data-testid="stHeader"],
[data-testid="stHeader"] {
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
    min-height: 0 !important;
    background: transparent !important;
    pointer-events: none !important;
}
[data-testid="stDecoration"] {
    display: none !important;
}

/* Logo green for decorative accents, deeper green for readable labels and buttons. */
:root{
  --brand-green:#34B197;
  --accent:#187561;
  --accent-dark:#105B4B;
  --accent-rgb:24 117 97;
  --ink:#0B1110;
  --ink-soft:#203D36;
  --muted:#4E675F;
  --muted-light:#5A7068;
  --surface:#F7FBF9;
  --mint:#E9F7F2;
  --line-soft:#E3EEE9;
  --line:#D2E4DD;
  --line-strong:#ADD1C4;
}
html,body,[class*="css"]{font-family:var(--website-font);color:var(--ink)}.stApp{background:#FFFFFF}
.block-container{max-width:1320px;padding-top:1.5rem!important;padding-bottom:3.5rem}#MainMenu,footer{visibility:hidden}
.brandbar{position:relative;z-index:1;display:flex;align-items:center;justify-content:space-between;padding:4px 0 24px;border-bottom:1px solid var(--line-soft);margin-bottom:30px;opacity:1!important;filter:none!important;background:transparent!important}
.brandbar{flex-wrap:wrap;gap:12px}
.brand-logo{display:block;width:230px;max-width:100%;height:auto}
.top-pill{background:var(--mint);color:var(--accent);border:1px solid var(--line-soft);border-radius:99px;padding:8px 13px;font-size:11px;font-weight:700;letter-spacing:.5px}
.eyebrow,.section-label{color:var(--accent);font-size:11px;letter-spacing:1.7px;font-weight:800;text-transform:uppercase}.hero{padding:4px 0 25px}.hero h1{font-family:var(--website-font);font-size:42px;line-height:1.12;letter-spacing:-1.5px;font-weight:800;color:var(--ink);margin:10px 0}.hero p{color:var(--muted);font-size:15px;max-width:700px;line-height:1.65;margin:0}
.section-label{color:var(--muted);margin:12px 0}.metric{background:var(--surface);border:1px solid var(--line-soft);border-radius:13px;padding:13px 15px}.metric-label{color:var(--muted);font-size:10px;letter-spacing:1.2px;font-weight:800;text-transform:uppercase}.metric-value{color:var(--ink-soft);font-family:var(--website-font);font-size:21px;font-weight:800;margin-top:4px}.note{color:var(--muted);font-size:11px;line-height:1.5}
div.stButton>button{border-radius:11px;border:0;background:linear-gradient(100deg,var(--accent),var(--accent));color:white;font-weight:700;min-height:48px;box-shadow:0 7px 16px rgb(var(--accent-rgb) / 0.180)}div.stButton>button:hover{background:linear-gradient(100deg,var(--accent),var(--accent));color:white;border:0}
/* Unified, compact image input controls */
div[data-testid="stFileUploader"]{background:#FFFFFF;border:1px solid var(--line);border-radius:11px;padding:5px 8px;min-height:68px;box-shadow:0 1px 2px rgb(var(--accent-rgb) / 0.031)}
div[data-testid="stFileUploader"] section{padding:3px 5px;min-height:54px;align-items:center}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]{background:#FFFFFF;border:0;min-height:52px;padding:4px 5px}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"]{color:var(--muted);font-size:12px}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button{border:1px solid var(--line)!important;border-radius:8px!important;background:var(--surface)!important;color:var(--ink-soft)!important;min-height:38px!important;padding:0 14px!important;font-weight:600!important;box-shadow:none!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button:hover{background:var(--mint)!important;border-color:var(--line-strong)!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] small{color:var(--muted)!important}
div[class*="st-key-reference_open_camera"] button,div[class*="st-key-comparison_open_camera"] button{width:100%!important;min-width:0!important;height:68px!important;min-height:68px!important;padding:0 12px!important;border-radius:11px!important;font-size:12px!important;font-weight:700!important;line-height:1.2!important;background:var(--surface)!important;color:var(--ink-soft)!important;border:1px solid var(--line)!important;box-shadow:0 1px 2px rgb(var(--accent-rgb) / 0.031)!important;white-space:nowrap!important}
div[class*="st-key-reference_open_camera"] button:hover,div[class*="st-key-comparison_open_camera"] button:hover{background:var(--mint)!important;border-color:var(--line)!important;color:var(--accent)!important}

div[data-testid="stImage"] img{border-radius:10px;object-fit:contain;background:var(--line-soft)}
.selected-preview-heading{display:flex;align-items:center;justify-content:space-between;margin:13px 0 9px;color:var(--muted);font-size:10px;font-weight:800;letter-spacing:1.15px}
.selected-preview-ready{color:#21845B;background:#EAF7F0;border:1px solid #D5EDE0;border-radius:99px;padding:5px 9px;font-size:9px;letter-spacing:.65px}
.selected-image-meta{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 14px;margin-top:8px;background:var(--surface);border:1px solid var(--line-soft);border-radius:10px}
.selected-image-file{display:flex;flex-direction:column;gap:4px;min-width:0}
.selected-image-file strong{font-size:13px;color:var(--ink-soft);overflow-wrap:anywhere}
.selected-image-file span{font-size:10px;color:var(--muted)}
.selected-image-note{font-size:10px;color:var(--muted);text-align:right;line-height:1.45;max-width:48%}
.selected-details{height:216px;min-height:216px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;padding:14px 15px!important;overflow:hidden}
div[class*="st-key-reference_preview_image"],div[class*="st-key-comparison_preview_image"]{height:216px;min-height:216px;box-sizing:border-box;display:flex;align-items:center;justify-content:center;overflow:hidden;background:var(--line-soft);border-radius:10px;padding:0!important}
div[class*="st-key-reference_preview_image"] [data-testid="stImage"],div[class*="st-key-comparison_preview_image"] [data-testid="stImage"]{width:100%;margin:0!important}
div[class*="st-key-reference_preview_image"] img,div[class*="st-key-comparison_preview_image"] img{height:216px!important;width:100%!important;object-fit:contain!important;border-radius:10px!important;background:var(--line-soft)!important}

div[data-testid="stButton"] button{min-height:32px;font-size:10px;padding:0 4px} div[data-testid="stButton"] button[kind="secondary"]{background:var(--line-soft);color:var(--ink-soft);border:1px solid var(--line);box-shadow:none}
/* Sample photo buttons: the photo itself is the clickable control. */
div[class*="st-key-reference_sample_"] button,div[class*="st-key-comparison_sample_"] button{height:112px!important;min-height:112px!important;width:100%!important;padding:0!important;border-radius:10px!important;overflow:hidden!important;background-size:cover!important;background-position:center!important;background-repeat:no-repeat!important;color:transparent!important;font-size:0!important;line-height:0!important;border:1px solid var(--line)!important;box-shadow:0 2px 6px rgb(var(--accent-rgb) / 0.063)!important;transition:all .16s ease!important}
div[class*="st-key-reference_sample_"] button p,div[class*="st-key-comparison_sample_"] button p{visibility:hidden!important}
div[class*="st-key-reference_sample_"] button:hover,div[class*="st-key-comparison_sample_"] button:hover{transform:translateY(-2px);border:2px solid var(--brand-green)!important;box-shadow:0 7px 16px rgb(var(--accent-rgb) / 0.169)!important}
div[class*="st-key-reference_sample_"] button[kind="primary"],div[class*="st-key-comparison_sample_"] button[kind="primary"]{border:3px solid var(--brand-green)!important;box-shadow:0 0 0 2px rgb(var(--accent-rgb) / 0.133),0 6px 16px rgb(var(--accent-rgb) / 0.169)!important}
 .metric{background:#fff;border:1px solid var(--line-soft);border-radius:13px;padding:15px 17px;box-shadow:0 3px 12px rgb(var(--accent-rgb) / 0.031)}
.status-card{height:72px;min-height:72px;box-sizing:border-box;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 15px;box-shadow:0 2px 9px rgb(var(--accent-rgb) / 0.031);display:flex;flex-direction:column;justify-content:center;gap:5px}
.status-value{font-family:var(--website-font);font-size:19px;line-height:1.2;font-weight:800;color:var(--ink-soft);overflow-wrap:anywhere}
.status-value.online{font-family:var(--website-font);font-size:14px;color:#14834C;font-weight:700}
.status-value.warning{font-family:var(--website-font);font-size:13px;color:#A66A12;font-weight:700}
.status-value.offline{font-family:var(--website-font);font-size:14px;color:#B54747;font-weight:700}
.status-card.engine-active{background:#DDF2E9;border-color:#DDF2E9;box-shadow:none}
.status-card.engine-active .metric-label{color:#32805E}
.status-card.engine-active .status-value{color:#008B48}
.status-card.engine-inactive{background:var(--mint);border-color:var(--line-soft)}
.status-card.engine-inactive .metric-label{color:var(--muted)}
.panel-heading{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}
.panel-heading b{font-size:15px;color:var(--ink-soft)}
.image-index{font-size:10px;font-weight:800;letter-spacing:1px;color:var(--accent);background:var(--mint);border:1px solid var(--line-soft);border-radius:7px;padding:6px 8px}
.input-control-label{font-size:9px;font-weight:800;letter-spacing:1.05px;color:var(--muted);text-transform:uppercase;margin:2px 0 8px}
.input-label,.gallery-heading,.details-kicker{font-size:10px;font-weight:800;letter-spacing:1.1px;color:var(--muted);text-transform:uppercase;margin:2px 0 8px}
.camera-action-label{font-size:9px;font-weight:800;letter-spacing:1px;color:var(--muted);margin:2px 0 8px}
.input-helper{font-size:10px;color:var(--muted);margin:3px 0 8px}
.input-helper span{color:var(--muted-light)}
div[data-testid="stFileUploader"]{min-height:72px}

.gallery-heading{margin:17px 0 10px}.gallery-heading span{font-weight:500;letter-spacing:0;text-transform:none;color:var(--muted-light);margin-left:7px}
.sample-caption{text-align:center;color:var(--muted);font-size:9px;font-weight:600;letter-spacing:.5px;margin:4px 0 7px}.sample-caption.active{color:var(--accent);font-weight:800}
.selected-preview-heading{display:flex;align-items:center;justify-content:space-between;margin:16px 0 9px;color:var(--muted);font-size:10px;font-weight:800;letter-spacing:1.15px}
.selected-preview-ready{color:#21845B;background:#EAF7F0;border:1px solid #D5EDE0;border-radius:99px;padding:5px 9px;font-size:9px;letter-spacing:.65px}
.selected-details{padding:14px 12px;border:1px solid var(--line-soft);border-radius:10px;background:var(--surface);min-height:100%}
.details-kicker{margin-bottom:8px}.details-filename{font-size:14px;font-weight:800;color:var(--ink-soft);overflow-wrap:anywhere;margin-bottom:14px}
.details-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px 8px}.details-grid div{display:flex;flex-direction:column;gap:4px}.details-grid span{font-size:8px;letter-spacing:.8px;color:var(--muted);font-weight:800}.details-grid strong{font-size:11px;color:var(--ink-soft);overflow-wrap:anywhere}.details-grid .details-status{color:#16834C}
.selected-details p{font-size:10px;color:var(--muted);line-height:1.5;margin:14px 0 0}



@media(max-width:700px){div[class*="st-key-reference_sample_"] button,div[class*="st-key-comparison_sample_"] button{height:76px!important;min-height:76px!important}}
[data-testid="stExpander"]{background:white;border:1px solid var(--line-soft);border-radius:12px}hr{border-color:var(--line-soft)}
[data-testid="stTabs"] button{font-weight:700!important;font-size:12px!important}
@media(max-width:700px){
.hero h1{font-size:30px}.brandmeta{display:none}
.status-card{height:72px;min-height:72px;padding:9px}.status-value{font-size:15px}
.selected-details{padding:10px}.details-filename{font-size:12px}
}


/* Truverion image source controls — restrained, matched professional cards */
div[class*="st-key-reference_upload_card"],div[class*="st-key-comparison_upload_card"],
div[class*="st-key-reference_camera_card"],div[class*="st-key-comparison_camera_card"]{
  box-sizing:border-box;min-height:142px;height:142px;padding:14px 14px 11px;
  border:1px solid var(--line);border-radius:12px;background:#FFFFFF;
  box-shadow:0 2px 7px rgb(var(--accent-rgb) / .035);overflow:hidden
}
div[class*="st-key-reference_camera_card"],div[class*="st-key-comparison_camera_card"]{
  background:#FFFFFF;border-color:var(--line);box-shadow:0 2px 7px rgb(var(--accent-rgb) / .035)
}
.input-card-heading{display:flex;align-items:center;gap:10px;min-height:40px;margin:0 0 12px}
.input-card-icon{width:34px;height:34px;flex:0 0 34px;border-radius:9px;display:flex;align-items:center;justify-content:center}
.input-card-icon svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.upload-icon,.camera-icon{background:var(--mint);color:var(--accent)}
.input-card-heading strong{display:block;color:var(--ink-soft);font-size:13px;font-weight:700;line-height:1.3}
.input-card-heading small{display:block;color:var(--muted);font-size:10px;line-height:1.4;margin-top:3px}
/* Keep the native Streamlit uploader functional, but remove its extra nested dropzone chrome and clipped helper text. */
div[data-testid="stFileUploader"]{background:transparent!important;border:0!important;border-radius:0!important;padding:0!important;min-height:0!important;box-shadow:none!important}
div[data-testid="stFileUploader"] section{padding:0!important;min-height:0!important;align-items:center}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]{background:transparent!important;border:0!important;min-height:44px!important;padding:0!important;gap:8px!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"]{display:none!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] small{display:none!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button{border:1px solid var(--line)!important;border-radius:8px!important;background:var(--surface)!important;color:var(--ink-soft)!important;min-height:38px!important;padding:0 15px!important;font-size:11px!important;font-weight:650!important;box-shadow:none!important;white-space:nowrap!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button:hover{background:var(--mint)!important;border-color:var(--line-strong)!important;color:var(--accent)!important}
/* Keep the camera action distinct within its white card. */
div[class*="st-key-reference_camera_card"] button,div[class*="st-key-comparison_camera_card"] button{
  width:100%!important;min-height:44px!important;height:44px!important;margin:0!important;
  border-radius:8px!important;border:1px solid var(--accent)!important;
  background:var(--accent)!important;color:#FFFFFF!important;
  font-size:12px!important;font-weight:700!important;box-shadow:0 2px 5px rgb(var(--accent-rgb) / .13)!important
}
div[class*="st-key-reference_camera_card"] button:hover,div[class*="st-key-comparison_camera_card"] button:hover{
  background:var(--accent)!important;border-color:var(--accent)!important;color:#FFFFFF!important
}
.input-helper{font-size:10px;color:var(--muted);margin:8px 0 12px}
.input-helper span{color:var(--line-strong)}
@media(max-width:700px){
  div[class*="st-key-reference_upload_card"],div[class*="st-key-comparison_upload_card"],
  div[class*="st-key-reference_camera_card"],div[class*="st-key-comparison_camera_card"]{
    min-height:142px;height:142px;padding:11px 10px 9px
  }
  .input-card-heading{gap:7px;margin-bottom:9px}
  .input-card-heading strong{font-size:12px}
  .input-card-heading small{font-size:9px}
}

/* --- Professional dashboard refinements --- */
.status-card{height:78px;min-height:78px;box-sizing:border-box;background:#FFFFFF;border:1px solid var(--line-soft);border-radius:16px;padding:16px 18px;box-shadow:0 2px 10px rgb(var(--accent-rgb) / .04);display:flex;flex-direction:column;justify-content:center;gap:6px}
.metric-label{font-size:10px;letter-spacing:2px;text-transform:uppercase;font-weight:800;color:var(--muted)}
.status-value{font-family:var(--website-font);font-size:18px;line-height:1.2;font-weight:800;color:var(--ink-soft)}
.status-card.prof-engine{background:#DEF4E8;border-color:#D7EEDD;box-shadow:none}
.status-card.prof-engine .metric-label{color:#84A395}
.engine-label-row{display:flex;align-items:center;gap:10px}
.engine-chip-icon{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:999px;background:#EAF8F0;color:#59B982;font-size:10px;font-weight:800;line-height:1}
.engine-main-row{display:flex;align-items:center;gap:12px;margin-top:2px}
.engine-shield{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:999px;color:#19B56F;font-size:18px;line-height:1}
.status-value.engine-ready{color:#0D9C5D;font-size:17px}
.status-card.prof-engine.engine-inactive{background:var(--mint);border-color:var(--line)}
.status-card.prof-engine.engine-inactive .metric-label{color:var(--muted)}
.status-card.prof-engine.engine-inactive .engine-chip-icon{background:var(--mint);color:var(--muted)}
.status-card.prof-engine.engine-inactive .engine-shield{color:var(--muted)}
.status-value.engine-inactive{color:var(--muted);font-size:16px}

.panel-heading{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
.panel-heading-left{display:flex;align-items:center;gap:12px}
.panel-title-icon{display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:10px;color:var(--accent);background:var(--mint);font-size:15px;font-weight:800;line-height:1}
.panel-heading b{font-size:18px;color:var(--ink-soft);font-weight:800}
.image-index{font-size:10px;font-weight:800;letter-spacing:1.8px;color:var(--accent);background:var(--mint);border:1px solid var(--line);padding:10px 14px;border-radius:10px}

.chooser-shell{border:1px dashed var(--line);border-radius:16px;padding:18px 20px 16px;margin:4px 0 10px}
div[class*="st-key-reference_option_upload"],div[class*="st-key-comparison_option_upload"],
div[class*="st-key-reference_option_camera"],div[class*="st-key-comparison_option_camera"]{
  min-height:196px;height:196px;border-radius:14px;box-sizing:border-box;padding:6px 0;background:transparent
}
.option-card-head{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:10px;margin-bottom:12px}
.option-icon{width:54px;height:54px;border-radius:16px;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:700;line-height:1}
.option-icon.upload{background:var(--mint);color:var(--accent)}
.option-icon.camera{background:var(--mint);color:var(--accent)}
.option-text strong{display:block;font-size:14px;line-height:1.4;color:var(--ink-soft);font-weight:800}
.option-text small{display:block;font-size:10px;line-height:1.45;color:var(--muted);margin-top:4px}
.or-stack{height:196px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px}
.or-line{display:block;width:1px;height:58px;background:var(--line)}
.or-text{font-size:11px;font-weight:800;letter-spacing:1.6px;color:var(--muted)}
.option-footnote{margin-top:12px;text-align:center;font-size:10px;color:var(--muted-light);font-weight:700}
.option-footnote.camera{color:var(--muted)}

div[data-testid="stFileUploader"]{background:transparent;border:0;padding:0;min-height:auto;box-shadow:none}
div[data-testid="stFileUploader"] section{padding:0;min-height:auto}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]{
  background:#FFFFFF;border:1px dashed var(--line);border-radius:13px;min-height:84px;padding:12px 12px 10px
}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"]{color:var(--muted);font-size:10px}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button{
  border:1px solid var(--line)!important;border-radius:10px!important;background:#FFFFFF!important;
  color:var(--ink-soft)!important;min-height:38px!important;padding:0 18px!important;font-size:12px!important;
  font-weight:700!important;box-shadow:none!important
}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button:hover{
  background:var(--surface)!important;border-color:var(--line-strong)!important
}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] small{
  color:var(--muted-light)!important;font-size:10px!important
}

div[class*="st-key-reference_option_camera"] button,div[class*="st-key-comparison_option_camera"] button{
  min-height:64px!important;height:64px!important;border-radius:12px!important;
  background:linear-gradient(95deg,var(--accent),var(--accent))!important;border:0!important;color:#FFFFFF!important;
  font-size:13px!important;font-weight:800!important;box-shadow:0 8px 18px rgb(var(--accent-rgb) / .18)!important
}
div[class*="st-key-reference_option_camera"] button:hover,div[class*="st-key-comparison_option_camera"] button:hover{
  background:linear-gradient(95deg,var(--accent),var(--accent-dark))!important;color:#FFFFFF!important
}

.gallery-heading{font-size:11px;font-weight:900;letter-spacing:2px;color:var(--muted);text-transform:uppercase;margin:14px 0 12px}
.gallery-heading span{font-size:12px;letter-spacing:0;font-weight:600;color:var(--muted-light);margin-left:10px;text-transform:none}

[data-testid="stExpander"]{background:#FFFFFF;border:1px solid var(--line-soft);border-radius:14px}
hr{border-color:var(--line-soft)}

@media(max-width:700px){
  .status-card{height:74px;min-height:74px;padding:14px 14px}
  .panel-heading b{font-size:16px}
  .chooser-shell{padding:14px 12px}
  .or-stack{height:42px;gap:8px;flex-direction:row}
  .or-line{width:42px;height:1px}
  div[class*="st-key-reference_option_upload"],div[class*="st-key-comparison_option_upload"],
  div[class*="st-key-reference_option_camera"],div[class*="st-key-comparison_option_camera"]{
    min-height:168px;height:168px
  }
}

div[class*="st-key-reference_chooser_shell"],div[class*="st-key-comparison_chooser_shell"]{border:1px dashed var(--line);border-radius:16px;padding:18px 20px 16px;margin:4px 0 10px}

/* Final professional polish */
div[data-testid="stVerticalBlockBorderWrapper"]{background:#FFFFFF;border:1px solid var(--line);border-radius:18px;box-shadow:0 2px 10px rgb(var(--accent-rgb) / .035)}
.status-card{height:74px;min-height:74px;border-radius:18px;padding:16px 20px;background:#FFFFFF;border:1px solid var(--line);box-shadow:0 2px 8px rgb(var(--accent-rgb) / .04);display:flex;flex-direction:column;justify-content:center;gap:6px}
.metric-label{font-size:10px;letter-spacing:2px;text-transform:uppercase;font-weight:800;color:var(--muted)}
.status-value{font-family:var(--website-font);font-size:18px;line-height:1.2;font-weight:800;color:var(--ink-soft)}
.status-card.prof-engine{background:#DDF1E7;border-color:#CFE8DA;box-shadow:none}
.engine-label-row{display:flex;align-items:center;gap:12px}.engine-main-row{display:flex;align-items:center;gap:12px;margin-top:2px}
.engine-chip-icon{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:999px;background:#ECF8F1;color:#63BC8B;font-size:10px;font-weight:800;line-height:1}
.engine-shield{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:999px;color:#46B97B;font-size:16px;line-height:1}
.status-value.engine-ready{font-size:15px;line-height:1.15;font-weight:800;color:#0D9C5D;max-width:190px}
.status-card.prof-engine.engine-inactive{background:var(--mint);border-color:var(--line)}.status-card.prof-engine.engine-inactive .metric-label{color:var(--muted)}
.status-card.prof-engine.engine-inactive .engine-chip-icon{background:var(--mint);color:var(--muted)}.status-card.prof-engine.engine-inactive .engine-shield{color:var(--muted)}.status-value.engine-inactive{color:var(--muted);font-size:16px}
.panel-heading{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}.panel-heading-left{display:flex;align-items:center;gap:12px}
.panel-heading b{font-size:17px;letter-spacing:-.01em;color:var(--ink-soft);font-weight:800}.panel-title-icon{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:10px;font-size:14px;background:var(--mint);color:var(--accent)}
.image-index{border-radius:11px;padding:10px 14px;font-size:10px;background:var(--mint);border:1px solid var(--line);color:var(--accent);font-weight:800;letter-spacing:1.8px}
div[class*="st-key-reference_chooser_shell"],div[class*="st-key-comparison_chooser_shell"]{border:1px dashed var(--line);border-radius:18px;padding:18px 22px 16px;margin:2px 0 12px;background:linear-gradient(180deg,var(--surface) 0%,var(--surface) 100%)}
div[class*="st-key-reference_option_upload"],div[class*="st-key-comparison_option_upload"],div[class*="st-key-reference_option_camera"],div[class*="st-key-comparison_option_camera"]{min-height:194px;height:194px;padding:8px 4px;background:transparent}
.option-card-head{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:10px;margin-bottom:12px}
.option-icon{width:50px;height:50px;border-radius:15px;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:700;line-height:1}.option-icon.upload,.option-icon.camera{background:var(--mint);color:var(--accent)}
.option-text strong{display:block;font-size:15px;line-height:1.4;color:var(--ink-soft);font-weight:800}.option-text small{display:block;font-size:10px;line-height:1.45;color:var(--muted);margin-top:4px}
.or-stack{height:194px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px}.or-line{display:block;width:1px;height:54px;background:var(--line)}.or-text{font-size:10px;font-weight:800;letter-spacing:2px;color:var(--muted-light)}
div[data-testid="stFileUploader"]{background:transparent;border:0;padding:0;min-height:auto;box-shadow:none}div[data-testid="stFileUploader"] section{padding:0;min-height:auto}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]{background:#FFFFFF;border:1px dashed var(--line);border-radius:14px;min-height:88px;padding:12px}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"]{color:var(--muted);font-size:10px}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button{border:1px solid var(--line)!important;border-radius:11px!important;background:#FFFFFF!important;color:var(--ink-soft)!important;min-height:40px!important;padding:0 20px!important;font-size:13px!important;font-weight:800!important;box-shadow:none!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button:hover{background:var(--surface)!important;border-color:var(--line-strong)!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] small{color:var(--muted-light)!important;font-size:10px!important}
div[class*="st-key-reference_option_camera"] button,div[class*="st-key-comparison_option_camera"] button{min-height:62px!important;height:62px!important;border-radius:13px!important;background:linear-gradient(95deg,var(--accent),var(--accent))!important;border:0!important;color:#FFFFFF!important;font-size:12px!important;font-weight:800!important;box-shadow:0 8px 18px rgb(var(--accent-rgb) / .16)!important}
div[class*="st-key-reference_option_camera"] button:hover,div[class*="st-key-comparison_option_camera"] button:hover{background:linear-gradient(95deg,var(--accent),var(--accent-dark))!important;color:#FFFFFF!important}
.option-footnote{margin-top:14px;text-align:center;font-size:10px;font-weight:700;color:var(--muted-light)}.option-footnote.camera{color:var(--muted-light)}
.gallery-heading{font-size:11px;font-weight:900;letter-spacing:2px;color:var(--muted);text-transform:uppercase;margin:12px 0 14px}.gallery-heading span{font-size:12px;letter-spacing:0;font-weight:600;color:var(--muted-light);margin-left:10px;text-transform:none}
.comparison-config-card{background:#FFFFFF;border:1px solid var(--line);border-radius:18px;padding:18px 18px 16px;box-shadow:0 2px 10px rgb(var(--accent-rgb) / .035);margin:4px 0 10px}.threshold-note{display:flex;gap:12px;align-items:flex-start;padding-top:30px;color:var(--muted);font-size:11px;line-height:1.6}.threshold-note-icon{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:999px;border:1px solid var(--muted-light);color:var(--muted);font-size:11px;font-weight:800;flex:0 0 18px;margin-top:1px}.comparison-helper{padding-top:11px;color:var(--muted);font-size:13px;line-height:1.5}.comparison-helper.ready{color:var(--muted)}
div.stButton > button[kind="primary"]{background:linear-gradient(90deg,var(--accent),var(--accent))!important;border:0!important;color:#FFFFFF!important;font-weight:800!important;box-shadow:0 10px 20px rgb(var(--accent-rgb) / .16)!important}div.stButton > button[kind="primary"]:hover{background:linear-gradient(90deg,var(--accent),var(--accent-dark))!important}
[data-testid="stSlider"] [data-baseweb="slider"]{padding-top:10px}[data-testid="stSlider"] [role="slider"]{box-shadow:0 0 0 5px rgb(var(--accent-rgb) / .12)!important;border:2px solid var(--accent)!important;background:var(--accent)!important}[data-testid="stSlider"] div[data-testid="stTickBarMin"]{background:var(--accent)!important;height:4px!important}[data-testid="stSlider"] div[data-testid="stTickBarMax"]{background:var(--line)!important;height:4px!important}[data-testid="stSlider"] label{font-weight:700;color:var(--ink-soft)}
[data-testid="stExpander"]{background:#FFFFFF;border:1px solid var(--line-soft);border-radius:14px}hr{border-color:var(--line-soft)}
@media(max-width:700px){.status-card{height:74px;min-height:74px;padding:14px 14px}.comparison-config-card{padding:14px 14px 12px}.threshold-note{padding-top:8px}.or-stack{height:42px;gap:8px;flex-direction:row}.or-line{width:42px;height:1px}}

/* Compact, clean final layout */
.status-card{height:62px!important;min-height:62px!important;padding:9px 16px!important;border-radius:15px!important;gap:4px!important}
.metric-label{font-size:9px!important;letter-spacing:1.7px!important}
.engine-label-row{gap:9px!important}
.engine-main-row{gap:9px!important;margin-top:0!important;flex-wrap:nowrap!important}
.engine-chip-icon{width:16px!important;height:16px!important;flex:0 0 16px!important}
.engine-shield{width:19px!important;height:19px!important;flex:0 0 19px!important;font-size:15px!important}
.status-value.engine-ready{font-size:14px!important;line-height:1.05!important;white-space:nowrap!important;max-width:none!important}
.status-value.engine-inactive{font-size:13px!important}
div[class*="st-key-reference_chooser_shell"],div[class*="st-key-comparison_chooser_shell"]{padding:10px 14px 9px!important;margin:0 0 8px!important;border-radius:14px!important;background:var(--surface)!important}
div[class*="st-key-reference_option_upload"],div[class*="st-key-comparison_option_upload"],div[class*="st-key-reference_option_camera"],div[class*="st-key-comparison_option_camera"]{min-height:142px!important;height:142px!important;padding:3px 2px!important}
.option-card-head{gap:6px!important;margin-bottom:7px!important}
.option-icon{width:38px!important;height:38px!important;border-radius:12px!important;font-size:21px!important}
.option-text strong{font-size:12px!important;line-height:1.25!important}
.option-text small{font-size:9px!important;margin-top:2px!important}
.or-stack{height:142px!important;gap:7px!important}
.or-line{height:38px!important;background:var(--line)!important}
.or-text{font-size:9px!important;letter-spacing:1.4px!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"]{min-height:48px!important;padding:5px 8px!important;border-radius:10px!important;background:#FFFFFF!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button{min-height:34px!important;padding:0 15px!important;border-radius:9px!important;font-size:11px!important}
div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"]{font-size:9px!important}
div[class*="st-key-reference_option_camera"] button,div[class*="st-key-comparison_option_camera"] button{min-height:48px!important;height:48px!important;border-radius:10px!important;font-size:11px!important;box-shadow:0 4px 10px rgb(var(--accent-rgb) / .12)!important}
.input-helper{font-size:9px!important;margin:5px 0 8px!important;color:var(--muted-light)!important}
.gallery-heading{margin:8px 0 9px!important}
.comparison-config-card,.threshold-note,.threshold-note-icon{display:none!important}
.threshold-note-compact{padding-top:34px;color:var(--muted);font-size:11px;line-height:1.4}
div[data-testid="stSlider"]{padding-top:0!important;margin-top:0!important}
div[data-testid="stSlider"] label{font-size:12px!important;font-weight:650!important;margin-bottom:0!important}
div[data-testid="stSlider"] [data-baseweb="slider"]{padding-top:3px!important;padding-bottom:0!important}
div[data-testid="stSlider"] [role="slider"]{box-shadow:none!important}
div.stButton > button[kind="primary"]{min-height:42px!important;height:42px!important;border-radius:10px!important;font-size:12px!important;box-shadow:0 5px 12px rgb(var(--accent-rgb) / .12)!important}
div.stButton > button[kind="primary"]:disabled{opacity:.55!important}
div[data-testid="stCaptionContainer"]{font-size:11px!important;color:var(--muted)!important;padding-top:5px!important}
@media(max-width:700px){.status-card{height:60px!important;min-height:60px!important;padding:8px 10px!important}.status-value.engine-ready{font-size:12px!important}div[class*="st-key-reference_chooser_shell"],div[class*="st-key-comparison_chooser_shell"]{padding:8px!important}div[class*="st-key-reference_option_upload"],div[class*="st-key-comparison_option_upload"],div[class*="st-key-reference_option_camera"],div[class*="st-key-comparison_option_camera"]{min-height:132px!important;height:132px!important}.or-stack{height:132px!important}.threshold-note-compact{padding-top:28px}}

/* Compact status and image controls */
.status-card.prof-engine{display:flex!important;flex-direction:column!important;align-items:flex-start!important;justify-content:center!important;gap:5px!important;padding:10px 16px!important;height:62px!important;min-height:62px!important}
.status-card.prof-engine .metric-label{margin:0!important;line-height:1!important;font-size:9px!important;letter-spacing:1.7px!important}
.status-card.prof-engine .status-value.engine-ready,.status-card.prof-engine .status-value.engine-inactive{font-size:14px!important;line-height:1.15!important;max-width:none!important}
.st-key-sdk_setup_help{padding-top:16px}
.status-card.prof-engine .engine-chip-icon,.status-card.prof-engine .engine-shield{display:none!important}

/* Hide the selected-file chips only. accept_multiple_files keeps the actual browse control mounted. */
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderFile"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderFile"],
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderFileName"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderFileName"],
div[class*="st-key-reference_option_upload"] [data-testid*="FileUploaderFile"],
div[class*="st-key-comparison_option_upload"] [data-testid*="FileUploaderFile"],
div[class*="st-key-reference_option_upload"] .uploadedFile,
div[class*="st-key-comparison_option_upload"] .uploadedFile,
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploader"] ul,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploader"] ul{
  display:none!important;visibility:hidden!important;height:0!important;min-height:0!important;
  margin:0!important;padding:0!important;overflow:hidden!important
}
/* Match the camera button dimensions to Upload Image. */
div[class*="st-key-reference_option_camera"] button,
div[class*="st-key-comparison_option_camera"] button{
  display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:center!important;
  gap:8px!important;width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;box-sizing:border-box!important;
  margin:0!important;border:0!important;border-radius:10px!important;background:var(--accent)!important;
  color:#FFFFFF!important;font-size:12px!important;font-weight:600!important;white-space:nowrap!important;box-shadow:0 4px 10px rgb(var(--accent-rgb) / .12)!important
}
div[class*="st-key-reference_option_camera"] button:hover,
div[class*="st-key-comparison_option_camera"] button:hover{background:var(--accent)!important;color:#FFFFFF!important}
div[class*="st-key-reference_option_camera"] button p,
div[class*="st-key-comparison_option_camera"] button p{margin:0!important;white-space:nowrap!important}

/* Keep the existing clean analysis result layout. */
.analysis-summary{display:grid;grid-template-columns:1.12fr .88fr;gap:16px;align-items:stretch;margin-bottom:6px}
.analysis-column{display:flex;flex-direction:column;gap:14px}
.analysis-status{padding:16px 18px;border-radius:12px;font-size:15px;font-weight:700;line-height:1.3}
.analysis-status.match{background:#EAF7F0;color:#0A8B53;border:1px solid #D4ECDF}
.analysis-status.no-match{background:#F7F3E5;color:#9B6A02;border:1px solid #EEE3BF}
.analysis-score-card,.analysis-run-card{background:#FFFFFF;border:1px solid var(--line);border-radius:14px;padding:18px 18px 16px;box-shadow:0 1px 6px rgb(var(--accent-rgb) / .03)}
.analysis-score-value{font-size:31px;line-height:1.1;font-weight:800;color:var(--ink-soft);margin-top:10px}
.analysis-card-title{font-size:14px;font-weight:800;color:var(--ink-soft);margin-bottom:14px}
.analysis-stat-row{display:flex;justify-content:space-between;align-items:flex-end;padding:10px 0;border-bottom:1px solid var(--line-soft);gap:18px}
.analysis-stat-row:last-of-type{border-bottom:0;padding-bottom:2px}
.analysis-stat-row span{font-size:12px;color:var(--muted)}
.analysis-stat-row strong{font-size:17px;color:var(--ink-soft);font-weight:800;white-space:nowrap}
@media(max-width:700px){.analysis-summary{grid-template-columns:1fr;gap:12px}.analysis-score-value{font-size:28px}}


/* UPLOAD IMAGE — style the real Streamlit browse button.
   The native button stays visible and clickable; only its default contents are replaced. */
div[class*="st-key-reference_option_upload"],
div[class*="st-key-comparison_option_upload"]{
  width:100%!important;min-width:0!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;
}
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploader"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploader"]{
  display:block!important;width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
  border:0!important;background:transparent!important;box-shadow:none!important;
}
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"]{
  display:block!important;width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
  border:0!important;background:transparent!important;box-shadow:none!important;
}
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"] button,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"] button{
  position:relative!important;display:flex!important;flex-direction:row!important;
  align-items:center!important;justify-content:center!important;gap:8px!important;
  width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  box-sizing:border-box!important;margin:0!important;padding:0 12px!important;
  border:1px solid var(--line)!important;border-radius:12px!important;
  background:#FFFFFF!important;background-color:#FFFFFF!important;
  color:var(--ink-soft)!important;box-shadow:none!important;
  font-size:0!important;font-weight:500!important;line-height:1!important;
  white-space:nowrap!important;overflow:hidden!important;opacity:1!important;
  cursor:pointer!important;
}
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"] button:hover,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"] button:hover{
  background:#FFFFFF!important;background-color:#FFFFFF!important;
  border-color:var(--line-strong)!important;color:var(--ink-soft)!important;
}
/* Hide only the default inner label/icon; keep the native button itself visible. */
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"] button > *,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"] button > *{
  display:none!important;
}
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"] button::before,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"] button::before{
  content:""!important;display:inline-block!important;flex:0 0 15px!important;
  width:15px!important;height:15px!important;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%231D6656' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 16V4'/%3E%3Cpath d='m7 9 5-5 5 5'/%3E%3Cpath d='M20 16.5v2A1.5 1.5 0 0 1 18.5 20h-13A1.5 1.5 0 0 1 4 18.5v-2'/%3E%3C/svg%3E") center/15px 15px no-repeat!important;
}
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"] button::after,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"] button::after{
  content:"Upload Image"!important;display:inline-block!important;flex:0 0 auto!important;
  color:var(--ink-soft)!important;font-family:inherit!important;font-size:13px!important;
  font-weight:500!important;line-height:1!important;white-space:nowrap!important;
}
/* Streamlit file-list rows are not needed: the callback stores bytes and rotates the widget key. */
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderFile"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderFile"],
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderFileName"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderFileName"],
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDeleteBtn"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDeleteBtn"]{
  display:none!important;
}

/* FINAL LAYOUT FIX: both control columns must occupy only one button row. */
div[class*="st-key-reference_option_upload"],
div[class*="st-key-comparison_option_upload"],
div[class*="st-key-reference_option_camera"],
div[class*="st-key-comparison_option_camera"]{
  position:relative!important;
  display:block!important;
  width:100%!important;min-width:0!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
  background:transparent!important;
}
div[class*="st-key-reference_option_upload"] > div,
div[class*="st-key-comparison_option_upload"] > div,
div[class*="st-key-reference_option_camera"] > div,
div[class*="st-key-comparison_option_camera"] > div{
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
}
/* Keep the uploader's real file input underneath a persistent visual button. */
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploader"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploader"],
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploader"] section,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploader"] section,
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"]{
  position:relative!important;z-index:1!important;display:block!important;
  width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
  border:0!important;background:transparent!important;box-shadow:none!important;
  gap:0!important;
}
/* The native button remains the click target, but its content is transparent. */
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzone"] button,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzone"] button{
  position:absolute!important;inset:0!important;z-index:2!important;
  display:block!important;width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;opacity:0!important;cursor:pointer!important;
  border:0!important;background:transparent!important;box-shadow:none!important;
}
/* Permanent white button face on the stable keyed container, above any transient file chip. */
div[class*="st-key-reference_option_upload"]::before,
div[class*="st-key-comparison_option_upload"]::before{
  content:""!important;position:absolute!important;inset:0!important;z-index:20!important;
  display:block!important;box-sizing:border-box!important;border:1px solid var(--line)!important;
  border-radius:12px!important;background-color:#FFFFFF!important;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%231D6656' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 16V4'/%3E%3Cpath d='m7 9 5-5 5 5'/%3E%3Cpath d='M20 16.5v2A1.5 1.5 0 0 1 18.5 20h-13A1.5 1.5 0 0 1 4 18.5v-2'/%3E%3C/svg%3E")!important;
  background-repeat:no-repeat!important;background-size:15px 15px!important;
  background-position:calc(50% - 54px) center!important;pointer-events:none!important;
}
div[class*="st-key-reference_option_upload"]::after,
div[class*="st-key-comparison_option_upload"]::after{
  content:"Upload Image"!important;position:absolute!important;left:calc(50% - 32px)!important;
  top:50%!important;transform:translateY(-50%)!important;z-index:21!important;
  display:block!important;color:var(--ink-soft)!important;font-family:inherit!important;
  font-size:13px!important;font-weight:500!important;line-height:1!important;
  white-space:nowrap!important;pointer-events:none!important;
}
/* Hide helper text; file chips remain underneath the opaque button face and are clipped. */
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploadDropzoneInstructions"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploadDropzoneInstructions"],
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploaderDropzoneInstructions"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploaderDropzoneInstructions"],
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploader"] small,
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploader"] small{
  display:none!important;
}
/* Remove the excess gallery gap after the one-line control row. */
.gallery-heading{margin:10px 0 9px!important;}

/* Match the upload and camera control heights. */

/* FINAL CORNER POLISH: one clipped rounded surface, matching camera geometry. */
div[class*="st-key-reference_option_upload"],
div[class*="st-key-comparison_option_upload"]{
  border-radius:11px!important;overflow:hidden!important;
  background:transparent!important;isolation:isolate!important;
}
div[class*="st-key-reference_option_upload"]::before,
div[class*="st-key-comparison_option_upload"]::before{
  inset:0!important;border-radius:11px!important;
  background-color:#FFFFFF!important;
  border:1px solid var(--line)!important;
  box-shadow:none!important;
  clip-path:inset(0 round 11px)!important;
}
div[class*="st-key-reference_option_upload"] [data-testid="stFileUploader"],
div[class*="st-key-comparison_option_upload"] [data-testid="stFileUploader"]{
  border-radius:11px!important;overflow:hidden!important;
}

/* Visual tokens drawn from the Truverion website. */
:root {
  --website-mint: #e3efeb;
  --website-teal: #32b194;
  --website-lime: #e1fe3a;
  --website-font: "DM Sans", "Segoe UI", Arial, sans-serif;
  --ink: #080a09;
  --ink-soft: #222826;
  --muted: #52525c;
  --accent: #12705d;
  --accent-dark: #0b5647;
  --brand-green: var(--website-teal);
  --accent-rgb: 18 112 93;
  --surface: #f5faf8;
  --mint: #edf6f2;
  --line: #cbdcd5;
  --line-soft: #dce8e3;
}

html body .stApp,
html body [data-testid="stAppViewContainer"],
html body [data-testid="stMain"] {
  background: var(--website-mint) !important;
  font-family: var(--website-font) !important;
  color: var(--ink);
}
.stApp :is(.stMarkdown, button, label, input, textarea) {
  font-family: var(--website-font);
}

.brandbar { margin-bottom: 0; border-bottom-color: var(--line); }
.truverion-hero {
  padding: clamp(26px, 4.5vw, 56px) 0 clamp(18px, 3vw, 30px);
}
.truverion-eyebrow {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  font: 500 11px/1.4 var(--website-font);
  text-transform: uppercase;
}
.truverion-eyebrow::before {
  content: "";
  width: 11px;
  height: 11px;
  flex: 0 0 11px;
  background:
    linear-gradient(var(--website-teal), var(--website-teal)) right top / 5px 5px no-repeat,
    linear-gradient(var(--website-teal), var(--website-teal)) right bottom / 5px 5px no-repeat,
    linear-gradient(var(--website-teal), var(--website-teal)) left bottom / 5px 5px no-repeat;
}
.stApp .truverion-hero h1 {
  margin: 9px 0 12px;
  padding: 0;
  color: var(--ink);
  font: 400 clamp(34px, 5.3vw, 66px)/1.02 var(--website-font);
  letter-spacing: -.055em;
  text-wrap: balance;
}
.stApp .truverion-hero p {
  margin: 0;
  max-width: 60ch;
  color: var(--muted);
  font: 400 clamp(15px, 1.6vw, 17px)/1.45 var(--website-font);
}

/* The white work surfaces reference the product cards on the website. */
.stApp div[data-testid="stVerticalBlockBorderWrapper"],
.stApp [data-testid="stVerticalBlock"][style*="border"] {
  background: #fff;
  border-radius: 14px;
}
.stApp .stButton button[kind="primary"]:not([class*="st-key-"][class*="_sample_"] button):not(:is(.st-key-reference_option_camera, .st-key-comparison_option_camera) button) {
  border-radius: 999px !important;
}
.stApp button:focus-visible {
  outline: 2px solid var(--accent-dark);
  outline-offset: 2px;
}


/* Keep the two image actions aligned and use the same upload-button shape. */
.stApp :is(.st-key-reference_option_camera, .st-key-comparison_option_camera) button[kind="primary"] {
  height: 46px !important;
  min-height: 46px !important;
  border-radius: 12px !important;
  box-shadow: none !important;
}
.stApp :is(.st-key-reference_option_camera, .st-key-comparison_option_camera) button p,
.stApp :is(.st-key-reference_option_upload, .st-key-comparison_option_upload)::after {
  font: 500 14px/1.2 var(--website-font) !important;
}
.stApp :is(.st-key-reference_option_upload, .st-key-comparison_option_upload)::before {
  background-position: calc(50% - 56px) center !important;
}
.stApp :is(.st-key-reference_option_upload, .st-key-comparison_option_upload)::after {
  left: calc(50% - 34px) !important;
}

.stApp .truverion-hero h1 { font-weight: 650; letter-spacing: -.045em; }
.stApp :is(.metric-label, .section-label, .gallery-heading, .details-kicker,
           .selected-preview-heading, .details-grid span, .image-index) {
  font: 650 12px/1.4 var(--website-font) !important;
  letter-spacing: .04em !important;
  color: var(--muted) !important;
}
.stApp .panel-heading b { font: 650 18px/1.25 var(--website-font); }
.stApp :is(.gallery-heading span, .details-grid strong, .selected-details p) {
  font-size: 13px;
  line-height: 1.45;
  color: var(--ink-soft);
}
.stApp .sample-caption {
  font-size: 11px;
  line-height: 1.35;
  letter-spacing: 0;
  overflow-wrap: anywhere;
}
.stApp .selected-preview-ready {
  font-size: 11px;
  letter-spacing: .02em;
}
</style>""",unsafe_allow_html=True)
def pil_rgb(data):
    """Read an image in display orientation without changing its source dimensions."""
    with Image.open(io.BytesIO(data)) as image:
        return np.asarray(ImageOps.exif_transpose(image).convert('RGB'))



def store_uploaded_image(slot, widget_key):
    """Copy the selected file into app state, then rotate the uploader widget key.

    Rotating the key gives Streamlit a fresh, empty uploader on the next rerun.
    The image bytes remain available for comparison, but Streamlit's selected-file
    chip is no longer part of the rendered widget.
    """
    selected = st.session_state.get(widget_key)
    if selected is None:
        return

    st.session_state[f"{slot}_uploaded_bytes"] = selected.getvalue()
    st.session_state[f"{slot}_uploaded_format"] = (
        selected.name.rsplit(".", 1)[-1].upper() if "." in selected.name else "IMAGE"
    )
    st.session_state[f"{slot}_source"] = "upload"
    st.session_state[f"{slot}_selected_sample"] = None
    version_key = f"{slot}_upload_version"
    st.session_state[version_key] = int(st.session_state.get(version_key, 0)) + 1


@st.dialog("Take a photo", width="large")
def camera_capture_dialog(slot, title):
    st.markdown(f"**{title}**")
    st.caption("Position the face in the frame, then take the photo.")
    camera_key = f"{slot}_camera_dialog"
    captured = st.camera_input(
        "Camera preview",
        key=camera_key,
        label_visibility="collapsed",
    )
    left, right = st.columns([1, 1])
    with left:
        if captured is not None:
            if st.button("Use this photo", type="primary", use_container_width=True, key=f"{slot}_use_camera_photo"):
                st.session_state[f"{slot}_captured_bytes"] = captured.getvalue()
                st.session_state[f"{slot}_captured_name"] = f"{slot}-camera.jpg"
                st.session_state[f"{slot}_source"] = "camera"
                st.session_state[f"{slot}_selected_sample"] = None
                st.rerun()
        else:
            st.button("Use this photo", disabled=True, use_container_width=True, key=f"{slot}_use_camera_photo_disabled")
    with right:
        if st.button("Cancel", use_container_width=True, key=f"{slot}_cancel_camera"):
            st.rerun()


def pick_image(slot, title, index, sample_numbers):
    selected_key = slot + "_selected_sample"
    source_key = slot + "_source"
    st.session_state.setdefault(selected_key, None)
    st.session_state.setdefault(source_key, "empty")
    st.session_state.setdefault(f"{slot}_captured_bytes", None)
    st.session_state.setdefault(f"{slot}_captured_name", "")

    title_icon = "◎" if slot == "reference" else "✚"
    st.markdown(
        f'<div class="panel-heading">'
        f'<div class="panel-heading-left"><span class="panel-title-icon">{title_icon}</span><b>{title}</b></div>'
        f'<span class="image-index">{index}</span></div>',
        unsafe_allow_html=True,
    )

    upload_col, camera_col = st.columns([1, 1], gap="medium")
    st.session_state.setdefault(f"{slot}_upload_version", 0)
    st.session_state.setdefault(f"{slot}_uploaded_bytes", None)
    st.session_state.setdefault(f"{slot}_uploaded_format", "IMAGE")
    upload_widget_key = f"{slot}_upload_{st.session_state[f'{slot}_upload_version']}"
    with upload_col:
        with st.container(key=f"{slot}_option_upload"):
            st.file_uploader(
                "Upload image",
                type=["jpg", "jpeg", "png", "bmp", "webp"],
                key=upload_widget_key,
                on_change=store_uploaded_image,
                args=(slot, upload_widget_key),
                label_visibility="collapsed",
                accept_multiple_files=False,
            )
    with camera_col:
        with st.container(key=f"{slot}_option_camera"):
            if st.button(
                "Open Camera",
                icon=":material/photo_camera:",
                key=f"{slot}_open_camera",
                use_container_width=True,
                type="primary",
            ):
                camera_capture_dialog(slot, title)

    st.markdown(
        '<div class="gallery-heading">SAMPLE PHOTOS <span>Click a photo to select it</span></div>',
        unsafe_allow_html=True,
    )
    gallery = st.columns(5, gap="small")
    for col, number in zip(gallery, sample_numbers):
        sample_path = ROOT / "examples" / f"{number}.jpg"
        with col:
            if not sample_path.is_file():
                st.caption(f"Photo {number:02d} unavailable")
                continue
            photo = sample_path.read_bytes()
            is_selected = st.session_state[selected_key] == number and st.session_state[source_key] == "sample"
            widget_key = f"{slot}_sample_{number}"
            encoded = base64.b64encode(photo).decode("ascii")
            st.markdown(
                f'<style>div.st-key-{widget_key} button{{'
                f'background-image:url("data:image/jpeg;base64,{encoded}")!important;'
                f'}}</style>',
                unsafe_allow_html=True,
            )
            clicked = st.button(
                f"Select photo {number:02d}",
                key=widget_key,
                use_container_width=True,
                type="primary" if is_selected else "secondary",
                help=f"Select sample photo {number:02d}",
            )
            if clicked:
                st.session_state[selected_key] = number
                st.session_state[source_key] = "sample"
                st.rerun()
            st.markdown(
                f'<div class="sample-caption {"active" if is_selected else ""}">'
                f'{"✓ SELECTED" if is_selected else f"PHOTO {number:02d}"}</div>',
                unsafe_allow_html=True,
            )

    source = st.session_state[source_key]
    data, name = None, ""
    if source == "upload":
        data = st.session_state.get(f"{slot}_uploaded_bytes")
        name = f"upload.{st.session_state.get(f'{slot}_uploaded_format', 'IMAGE').lower()}"
    elif source == "camera":
        data = st.session_state.get(f"{slot}_captured_bytes")
        name = st.session_state.get(f"{slot}_captured_name") or f"{slot}-camera.jpg"
    elif source == "sample":
        number = st.session_state[selected_key]
        sample_path = ROOT / "examples" / f"{number}.jpg" if number else None
        if sample_path and sample_path.is_file():
            data, name = sample_path.read_bytes(), sample_path.name

    if data:
        try:
            rgb = pil_rgb(data)
        except Exception as exc:
            st.error(f"This image could not be opened: {exc}")
            return None
        h, w = rgb.shape[:2]
        st.markdown(
            '<div class="selected-preview-heading"><span>SELECTED IMAGE</span>'
            '<span class="selected-preview-ready">READY FOR COMPARISON</span></div>',
            unsafe_allow_html=True,
        )
        preview_col, details_col = st.columns([1.25, 1], gap="medium")
        with preview_col:
            with st.container(key=f"{slot}_preview_image"):
                st.image(normalized_preview(rgb, size=(900, 675)), use_container_width=True)
        with details_col:
            st.markdown(
                f'<div class="selected-details">'
                f'<div class="details-kicker">IMAGE DETAILS</div>'
                f'<div class="details-grid">'
                f'<div><span>RESOLUTION</span><strong>{w:,} × {h:,} px</strong></div>'
                f'<div><span>FILE SIZE</span><strong>{len(data) / 1024:.1f} KB</strong></div>'
                f'<div><span>FORMAT</span><strong>{html.escape(name.rsplit(".", 1)[-1].upper() if "." in name else "IMAGE")}</strong></div>'
                f'<div><span>STATUS</span><strong class="details-status">Ready</strong></div>'
                f'</div><p>Original image data and resolution are preserved for face comparison.</p>'
                f'</div>',
                unsafe_allow_html=True,
            )
    # Intentionally render no placeholder before an image is selected.
    # The sample gallery remains the next visible element in the panel.
    return data

def display_result(r,b1,b2):
    score = r.get('similarity')
    text_result = (r.get('result') or '').upper()
    matched = ('SAME PERSON' in text_result) if 'SAME PERSON' in text_result or 'DIFFERENT' in text_result else (score is not None and score >= r['threshold'])
    status_text = 'MATCH · Same person' if matched else 'NO MATCH · Different person'
    status_class = 'match' if matched else 'no-match'
    score_text = f'{score:.4f}' if score is not None else 'N/A'
    processing_text = f"{r['processing_time_ms']:.1f} ms"
    threshold_text = f"{r['threshold']:.2f}"

    st.markdown('<div class="section-label">03 — Analysis output</div>', unsafe_allow_html=True)
    with st.container(border=True):
        summary_html = (
            f'<div class="analysis-summary">'
            f'  <div class="analysis-column">'
            f'    <div class="analysis-status {status_class}">{status_text}</div>'
            f'    <div class="analysis-score-card">'
            f'      <div class="metric-label">Similarity score</div>'
            f'      <div class="analysis-score-value">{score_text}</div>'
            f'    </div>'
            f'  </div>'
            f'  <div class="analysis-column">'
            f'    <div class="analysis-run-card">'
            f'      <div class="analysis-card-title">Run details</div>'
            f'      <div class="analysis-stat-row"><span>Processing time</span><strong>{processing_text}</strong></div>'
            f'      <div class="analysis-stat-row"><span>Matching threshold</span><strong>{threshold_text}</strong></div>'
            f'    </div>'
            f'  </div>'
            f'</div>'
        )
        st.markdown(summary_html, unsafe_allow_html=True)
        st.divider()
        boxes = r.get('face_bboxes') or [None, None]
        c1, c2 = st.columns(2)
        for i, (col, data) in enumerate([(c1, b1), (c2, b2)]):
            with col:
                rgb = pil_rgb(data)
                bbox = boxes[i] if i < len(boxes) else None
                st.markdown(f'**Face {i+1} detection**')
                st.image(normalized_preview(rgb, bbox), use_container_width=True)
                st.caption(f'Original image · {rgb.shape[1]:,} × {rgb.shape[0]:,} px')
                crop = crop_face(rgb, bbox)
                if crop is not None:
                    st.caption('Detected face crop')
                    crop_image = ImageOps.fit(Image.fromarray(crop), (220, 220), method=Image.Resampling.LANCZOS)
                    st.image(crop_image, width=150)
                else:
                    st.caption('No face bounding box returned.')
    with st.expander('Technical details · bounding boxes and feature vectors'):
        features = r.get('face_features') or []
        technical_payload = {
            'sdk_result': r.get('result'),
            'face_bboxes': r.get('face_bboxes'),
            'input_image_dimensions': [list(pil_rgb(data).shape[1::-1]) for data in st.session_state.get('last_images', (b'', b''))],
            'feature_dimensions': [len(x) if x is not None else None for x in features],
            'threshold': r['threshold'],
            'processing_time_ms': r['processing_time_ms'],
        }
        st.code(json.dumps(technical_payload, indent=2), language='json')
        if features:
            st.download_button('Download feature vectors (JSON)', json.dumps({'image1': features[0], 'image2': features[1]}, separators=(',', ':')), file_name='truverion-face-features.json', mime='application/json')
            st.caption('Face feature vectors are sensitive biometric data. Handle them with appropriate consent, access controls and retention limits.')

logo_svg = (ROOT / "assets" / "truverion-logo.svg").read_bytes()
logo_data = base64.b64encode(logo_svg).decode("ascii")
st.markdown(
    f'''<div class="brandbar"><img class="brand-logo" src="data:image/svg+xml;base64,{logo_data}" alt="Truverion"><div class="top-pill">DEVELOPER PLAYGROUND&nbsp; • &nbsp;FACE SDK</div></div>
    <section class="truverion-hero" aria-labelledby="demo-title">
        <div class="truverion-eyebrow">Identity verification technology</div>
        <h1 id="demo-title">Face Recognition</h1>
        <p>Compare two face images and inspect the similarity score, match decision, and detections.</p>
    </section>''',
    unsafe_allow_html=True,
)
s=activation_status()
status_label = 'Recognition engine active' if s['ready'] else ('Activation required' if s['sdk_installed'] else 'SDK engine not detected')
status_class = 'online' if s['ready'] else ('warning' if s['sdk_installed'] else 'offline')
status_values = [
    ("ENGINE STATUS", status_label, status_class),
    ("SDK VERSION", s["sdk_version"], ""),
    ("DEFAULT THRESHOLD", "0.67", ""),
    ("RUNTIME", "Linux / CPU", ""),
]
status_cols = st.columns(4, gap="medium")
for col, (label, value, extra) in zip(status_cols, status_values):
    with col:
        if label == "ENGINE STATUS":
            card_class = "status-card prof-engine" if s["ready"] else "status-card prof-engine engine-inactive"
            engine_value_class = "ready" if s["ready"] else "inactive"
            st.markdown(
                f'<div class="{card_class}">'
                f'<div class="metric-label">{label}</div>'
                f'<div class="status-value engine-{engine_value_class}">{html.escape(value)}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="status-card"><div class="metric-label">{label}</div>'
                f'<div class="status-value {extra}">{html.escape(value)}</div></div>',
                unsafe_allow_html=True,
            )

if not s['ready']:
    with st.container(key='sdk_setup_help'), st.expander('SDK setup status and troubleshooting', expanded=True):
        st.write('The branded demo is available, but the native recognition engine has not activated in this process.')
        st.json({'SDK files detected':s['sdk_installed'],'engine/bin detected':s['engine_bin_present'],'offline license file detected':s['license_file_present'],'activation code':s['activation_code']})
        st.info('Install the vendor face-recognition_engine package into the project root, then set FR_LICENSE_KEY or place your authorized license.txt in the project root.')
        if import_error():st.caption(f'Python SDK import detail: {import_error()}')
st.markdown('<div class="section-label">01 — Select your images</div>',unsafe_allow_html=True)
c1,c2=st.columns(2,gap='large')
with c1:
    with st.container(border=True):b1=pick_image('reference','Reference image','IMAGE 01',range(1,6))
with c2:
    with st.container(border=True):b2=pick_image('comparison','Comparison image','IMAGE 02',range(6,11))
st.markdown('<div class="section-label">02 — Configure comparison</div>',unsafe_allow_html=True)
slider_col, note_col = st.columns([1.25, 1], gap='large')
with slider_col:
    threshold = st.slider(
        'Similarity threshold',
        0.0,
        1.0,
        0.67,
        0.01,
        label_visibility='visible',
    )
with note_col:
    st.markdown(
        '<div class="threshold-note-compact">Higher threshold = stricter matching.</div>',
        unsafe_allow_html=True,
    )
action_col, helper_col = st.columns([1.05, 4], gap='large')
with action_col:
    clicked = st.button(
        'Run comparison',
        icon=':material/arrow_forward:',
        type='primary',
        use_container_width=True,
        disabled=not (b1 and b2),
    )
with helper_col:
    if not (b1 and b2):
        st.caption('Select two images to enable comparison.')

if clicked:
    if not s['ready']:
        st.error('The SDK is not activated. Complete SDK installation and license setup first.')
    else:
        try:
            with st.spinner('Comparing face templates…'):
                m1=cv2.cvtColor(pil_rgb(b1),cv2.COLOR_RGB2BGR);m2=cv2.cvtColor(pil_rgb(b2),cv2.COLOR_RGB2BGR)
                result=compare_images(m1,m2,threshold)
            st.session_state['last_result']=result;st.session_state['last_images']=(b1,b2);st.session_state['last_signature']=(b1,b2,threshold)
        except Exception as exc:
            st.error(f'Comparison could not be completed: {exc}')
if st.session_state.get('last_signature') == (b1,b2,threshold) and 'last_result' in st.session_state:
    st.divider()
    display_result(st.session_state['last_result'],*st.session_state['last_images'])
st.markdown('<div style="text-align:center;padding:28px 0 4px;color:var(--muted-light);font-size:11px;letter-spacing:.5px">TRUVERION · FACE RECOGNITION PLAYGROUND · POWERED BY YOUR INSTALLED SDK</div>',unsafe_allow_html=True)
