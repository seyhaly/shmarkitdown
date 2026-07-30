from fastapi import FastAPI, UploadFile, File, HTTPException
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

# Allow CORS for all domains so the GitHub Pages frontend can access this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

md = MarkItDown()

@app.post("/upload")
async def convert_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")
    
    # Save the uploaded file temporarily
    try:
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        # Convert the document using MarkItDown
        result = md.convert(temp_file_path)
        
        # Clean up temporary file
        os.remove(temp_file_path)
        
        return {"markdown": result.text_content, "filename": file.filename}
    
    except Exception as e:
        # Clean up temporary file in case of error
        if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to convert file: {str(e)}")

@app.get("/")
def read_root():
    return {"message": "Markitdown API is running. Send a POST request with a file to /upload to convert it."}
