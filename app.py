
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GROQ_API_KEY")
PDF_FILE = BASE_DIR / "data" / "KLH_Document.pdf"

app = FastAPI(title="KLH Academic Rules Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key=API_KEY) if API_KEY else None


class ChatRequest(BaseModel):
    question: str = ""
    message: str = ""


@app.get("/")
def home():
    return {"message": "KLH Academic Rules Assistant is running!"}


@app.get("/api/health")
def health():
    return {
        "status": "running",
        "api_key_configured": bool(API_KEY),
        "pdf_exists": PDF_FILE.exists()
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    question = (request.question or request.message).strip()

    if not question:
        return {"answer": "Please enter your question.", "sources": []}

    if not client:
        return {"answer": "Groq API key is missing.", "sources": []}

    if not PDF_FILE.exists():
        return {"answer": "KLH PDF is missing.", "sources": []}

    try:
        reader = PdfReader(str(PDF_FILE))

        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append((page_number, text))

        if not pages:
            return {
                "answer": "No readable text found in the PDF.",
                "sources": []
            }

        keywords = set(question.lower().split())

        scored_pages = []
        for page_number, page_text in pages:
            page_words = set(page_text.lower().split())
            score = len(keywords.intersection(page_words))
            scored_pages.append((score, page_number, page_text))

        scored_pages.sort(
            key=lambda item: item[0],
            reverse=True
        )

        relevant_pages = [
            item for item in scored_pages if item[0] > 0
        ][:8]

        if not relevant_pages:
            return {
                "answer": "I could not find this information in the KLH document.",
                "sources": []
            }

        context = "\n\n".join(
            f"PDF Page {page_number}:\n{page_text}"
            for score, page_number, page_text in relevant_pages
        )

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are the KLH Academic Rules Assistant. "
                        "Answer using only the supplied PDF context. "
                        "Do not invent rules or numbers. "
                        "Give simple and clear answers. "
                        "If information is missing, say so."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"PDF context:\n{context}\n\n"
                        f"Question: {question}"
                    )
                }
            ],
            temperature=0.2,
        )

        answer = response.choices[0].message.content

        sources = [
            {
                "document": "KLH Academic Regulations PDF",
                "page": page_number
            }
            for score, page_number, page_text in relevant_pages
        ]

        return {
            "answer": answer or "No answer was generated.",
    "page_numbers": [page_number for score, page_number, page_text in relevant_pages]
        }

    except Exception as error:
        print("CHAT ERROR:", error)
        return {
            "answer": f"Backend error: {str(error)}",
            "sources": []
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
