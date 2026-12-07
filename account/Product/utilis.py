from fastapi import UploadFile
from pathlib import Path
from uuid import uuid4
from slugify import slugify #to genrat the urlshorhands
UPLOAD_FILE=Path("upload")
UPLOAD_FILE.mkdir(exist_ok=True)
async def save_upload_file(upload_file:UploadFile,sub_dir:str):
    if not upload_file or not upload_file.filename:
        return None
    ext=Path(upload_file.filename).suffix
    filename=f"{uuid4().hex}{ext}"
    dir_path=UPLOAD_FILE/sub_dir
    dir_path.mkdir(parents=True,exist_ok=True)
    file_path=dir_path/filename
    content= await upload_file.read()
    with file_path.open("wb") as a:
        a.write(content)
    return str(file_path)
def generate_sulg(text: str) -> str:
    base = slugify(text)
    return f"{base}-{uuid4().hex[:6]}"