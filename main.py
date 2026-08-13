import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from pydantic import BaseModel

app = FastAPI()

# تفعيل CORS لتسمح للفرونت إند بالاتصال بدون حظر
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# قراءة المفتاح من متغيرات البيئة على Render
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None


class TextRequest(BaseModel):
    text: str


@app.get("/")
def home():
    return {"status": "API is running successfully!"}


@app.post("/test-llm")
async def test_llm(payload: TextRequest):
    if not client:
        raise HTTPException(
            status_code=500, detail="GEMINI_API_KEY is not set."
        )

    try:
        prompt = f"قم بتلخيص النص التالي واستخراج المشاعر العامة منه:\n{payload.text}"

        response = client.models.generate_content(
            model="gemini-2.0-flash", contents=prompt
        )

        return {"input": payload.text, "llm_output": response.text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))