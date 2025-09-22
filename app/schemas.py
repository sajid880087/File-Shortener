from pydantic import BaseModel

class FileCreate(BaseModel):
    filename: str

class FileResponse(BaseModel):
    short_code: str
    download_url: str

    class Config:
        orm_mode = True
