from pydantic import BaseModel,Field,ConfigDict
class Base64CompareRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    image1:str=Field(...,description='Base64-encoded image bytes; data URI prefix is accepted.')
    image2:str=Field(...,description='Base64-encoded image bytes; data URI prefix is accepted.')
    threshold:float=Field(default=0.67,ge=0.0,le=1.0)
class HealthResponse(BaseModel):
    service:str; status:str; sdk_ready:bool; sdk_version:str; hardware_id:str
