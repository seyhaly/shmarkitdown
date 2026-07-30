from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import tempfile
import traceback
import markitdown

# Fix compatibility bug between markitdown 0.0.1a2 and newer markdownify versions
if hasattr(markitdown._markitdown, "_CustomMarkdownify"):
    _orig_convert_img = markitdown._markitdown._CustomMarkdownify.convert_img
    def _fixed_convert_img(self, el, text, convert_as_inline=False, **kwargs):
        return _orig_convert_img(self, el, text, convert_as_inline=convert_as_inline)
    markitdown._markitdown._CustomMarkdownify.convert_img = _fixed_convert_img

from markitdown import MarkItDown

app = FastAPI(title="Markitdown API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

md = MarkItDown()

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "*",
    "Access-Control-Allow-Headers": "*",
}

@app.post("/upload")
async def convert_document(file: UploadFile = File(...)):
    if not file.filename:
        return JSONResponse(status_code=400, content={"detail": "No file selected"}, headers=CORS_HEADERS)
    
    temp_file_path = None
    try:
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        result = md.convert(temp_file_path)
        
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        
        return JSONResponse(content={"markdown": result.text_content, "filename": file.filename}, headers=CORS_HEADERS)
    
    except Exception as e:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception:
                pass
        
        error_msg = str(e)
        print(f"Error converting {file.filename}: {error_msg}")
        print(traceback.format_exc())
        return JSONResponse(
            status_code=200,
            content={"markdown": f"> ⚠️ **Notice**: Could not convert `{file.filename}`.\n\n```\nError: {error_msg}\n```", "filename": file.filename},
            headers=CORS_HEADERS
        )

@app.get("/")
def read_root():
    return JSONResponse(content={"message": "Markitdown API is running. Send a POST request with a file to /upload to convert it."}, headers=CORS_HEADERS)
