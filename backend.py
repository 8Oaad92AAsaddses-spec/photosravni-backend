from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import base64
import os
from pydantic import BaseModel

app = FastAPI(title="ФотоСравни Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # для Vercel
    allow_methods=["*"],
    allow_headers=["*"],
)

YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")

class RecognizeRequest(BaseModel):
    image: str
    mimeType: str = "image/jpeg"

@app.post("/recognize")
async def recognize(req: RecognizeRequest):
    if not YANDEX_API_KEY:
        raise HTTPException(400, "YANDEX_API_KEY не установлен в переменных Railway")

    payload = {"mimeType": req.mimeType, "content": req.image}
    headers = {"Authorization": f"Api-Key {YANDEX_API_KEY}", "Content-Type": "application/json"}

    try:
        resp = requests.post(
            "https://ocr.api.cloud.yandex.net/ocr/v1/recognizeText",
            json=payload,
            headers=headers,
            timeout=20
        )
        resp.raise_for_status()
        data = resp.json()

        full_text = data.get("result", {}).get("textAnnotation", {}).get("fullText", "") or "Не удалось прочитать"
        product_name = full_text.strip().split('\n')[0][:150]

        return {"name": product_name, "fullText": full_text, "confidence": 90}
    except Exception as e:
        raise HTTPException(500, f"Yandex Vision ошибка: {str(e)}")