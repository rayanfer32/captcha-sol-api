from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image
import pytesseract
import io

from pydantic import BaseModel
import base64

app = FastAPI(
    title="Lightweight Tesseract OCR API",
    description="Upload an image or send base64 → get extracted text. Ready for Render.com",
    version="1.1"
)

class ImageBase64(BaseModel):
    image: str

@app.post("/ocr")
async def extract_text(file: UploadFile = File(...)):
    # Basic validation
    if not file.content_type or not file.content_type.startswith("image/"):
        return JSONResponse(
            content={"error": "Please upload an image file (jpg, png, etc.)"},
            status_code=400
        )

    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Extract text (default English)
        text = pytesseract.image_to_string(image)
        
        return {"text": text.strip()}
    
    except Exception as e:
        return JSONResponse(
            content={"error": f"Processing failed: {str(e)}"},
            status_code=500
        )

@app.post("/ocr-base64")
async def extract_text_base64(data: ImageBase64):
    try:
        # Remove metadata prefix if present (e.g., "data:image/jpeg;base64,")
        base64_data = data.image
        if "," in base64_data:
            base64_data = base64_data.split(",")[1]
        
        # Decode base64
        image_bytes = base64.b64decode(base64_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Extract text
        text = pytesseract.image_to_string(image)
        
        return {"text": text.strip()}
    
    except Exception as e:
        return JSONResponse(
            content={"error": f"Processing failed: {str(e)}"},
            status_code=500
        )


# For local testing only
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)