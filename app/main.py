from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .database import Base, engine, SessionLocal
from .models import File as FileModel
from .schemas import FileResponse as FileResponseSchema
from .utils import generate_short_code, UPLOAD_DIR
import shutil
import os

Base.metadata.create_all(bind=engine)


app = FastAPI(title="File Shortener App")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Allow CORS for all origins (for demo; restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/upload", response_model=FileResponseSchema)
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    short_code = generate_short_code()
    file_location = os.path.join(UPLOAD_DIR, short_code + "_" + file.filename)
    with open(file_location, "wb") as f:
        shutil.copyfileobj(file.file, f)
    db_file = FileModel(
        filename=file.filename,
        short_code=short_code,
        filepath=file_location
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return FileResponseSchema(
        short_code=short_code,
        download_url=f"/{short_code}"
    )

@app.get("/{short_code}")
def download_file(short_code: str, db: Session = Depends(get_db)):
    db_file = db.query(FileModel).filter(FileModel.short_code == short_code).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    db_file.downloads += 1
    db.commit()
    return FileResponse(db_file.filepath, filename=db_file.filename)

# Endpoint to get download count for a short link
# Endpoint to get download count for a short link
@app.get("/{short_code}/count")
def get_download_count(short_code: str, db: Session = Depends(get_db)):
    db_file = db.query(FileModel).filter(FileModel.short_code == short_code).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    return {"short_code": short_code, "downloads": db_file.downloads}


from fastapi.responses import FileResponse, HTMLResponse

# Serve the static HTML UI
@app.get("/", response_class=HTMLResponse)
def index():
    with open("app/static/index.html", encoding="utf-8") as f:
        return f.read()
