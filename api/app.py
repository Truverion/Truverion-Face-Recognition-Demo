from contextlib import asynccontextmanager
from pathlib import Path
import sys
from fastapi import FastAPI,File,Form,HTTPException,UploadFile
from fastapi.middleware.cors import CORSMiddleware
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from api.schemas import Base64CompareRequest,HealthResponse
from truverion_sdk.images import decode_base64_image,decode_image_bytes,vendor_compatible_payload
from truverion_sdk.runtime import activation_status,compare_images
MAX_IMAGE_BYTES=15*1024*1024
@asynccontextmanager
async def lifespan(app:FastAPI):
    activation_status(); yield
app=FastAPI(title='Truverion Face Recognition API',summary='1:1 face comparison powered by the installed Linux recognition SDK.',version='1.0.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_credentials=False,allow_methods=['GET','POST'],allow_headers=['*'])
@app.get('/',tags=['Service'])
def root():return {'service':'Truverion Face Recognition API','version':app.version,'docs':'/docs','health':'/health'}
@app.get('/health',response_model=HealthResponse,tags=['Service'])
def health():
    s=activation_status()
    return HealthResponse(service='Truverion Face Recognition API',status='ready' if s['ready'] else 'sdk_unavailable',sdk_ready=s['ready'],sdk_version=s['sdk_version'],hardware_id=s['hardware_id'])
def run_compare(mat1,mat2,threshold):
    s=activation_status()
    if not s['ready']:
        raise HTTPException(503,detail={'message':'Recognition SDK is not ready.','sdk_installed':s['sdk_installed'],'engine_bin_present':s['engine_bin_present'],'license_file_present':s['license_file_present'],'activation_code':s['activation_code'],'hint':'Install the vendor engine package and configure FR_LICENSE_KEY or license.txt.'})
    try:return vendor_compatible_payload(compare_images(mat1,mat2,threshold))
    except ValueError as e:raise HTTPException(422,detail=str(e)) from e
    except RuntimeError as e:raise HTTPException(503,detail=str(e)) from e
    except Exception as e:raise HTTPException(500,detail='Face comparison failed inside the recognition engine.') from e
@app.post('/api/compare_face',tags=['Face comparison'])
async def compare_face_api(image1:UploadFile=File(...),image2:UploadFile=File(...),threshold:float=Form(default=0.67,ge=0.0,le=1.0)):
    for name,upload in [('image1',image1),('image2',image2)]:
        if upload.content_type and not upload.content_type.startswith('image/'):raise HTTPException(415,detail=f'{name} must be an image.')
    b1=await image1.read(MAX_IMAGE_BYTES+1); b2=await image2.read(MAX_IMAGE_BYTES+1)
    if len(b1)>MAX_IMAGE_BYTES or len(b2)>MAX_IMAGE_BYTES:raise HTTPException(413,detail='Each image must be 15 MB or smaller.')
    try:m1=decode_image_bytes(b1)
    except ValueError as e:raise HTTPException(422,detail=f'image1: {e}') from e
    try:m2=decode_image_bytes(b2)
    except ValueError as e:raise HTTPException(422,detail=f'image2: {e}') from e
    return run_compare(m1,m2,threshold)
@app.post('/api/compare_face_base64',tags=['Face comparison'])
def compare_face_base64_api(payload:Base64CompareRequest):
    try:m1=decode_base64_image(payload.image1)
    except ValueError as e:raise HTTPException(422,detail=f'image1: {e}') from e
    try:m2=decode_base64_image(payload.image2)
    except ValueError as e:raise HTTPException(422,detail=f'image2: {e}') from e
    return run_compare(m1,m2,payload.threshold)
if __name__=='__main__':
    import uvicorn; uvicorn.run('api.app:app',host='0.0.0.0',port=8000)
