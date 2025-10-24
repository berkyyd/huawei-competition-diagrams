from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from backend.services.pdf_processor import PDFProcessor
from backend.services.vector_store import VectorStore
from backend.services.rag_engine import RAGEngine
import glob

load_dotenv()

app = FastAPI(title="Huawei Cloud Tech Recommender")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Initialize services
pdf_processor = PDFProcessor()
vector_store = VectorStore(api_key=os.getenv("OPENAI_API_KEY"))
rag_engine = RAGEngine(
    api_key=os.getenv("OPENAI_API_KEY"),
    vector_store=vector_store
)

# Startup: Otomatik PDF yükleme
@app.on_event("startup")
async def startup_event():
    """Uygulama başlarken data/ klasöründeki PDF'leri otomatik yükle"""
    data_folder = "data"
    if os.path.exists(data_folder):
        pdf_files = glob.glob(os.path.join(data_folder, "*.pdf"))
        
        # Eğer vektör store boşsa ve PDF varsa, yükle
        if not vector_store.is_ready() and pdf_files:
            print(f"\n{'='*60}")
            print(f"[PDF] {len(pdf_files)} adet PDF dosyasi bulundu, yukleniyor...")
            print(f"{'='*60}\n")
            
            for pdf_path in pdf_files:
                try:
                    print(f"[Islem] Isleniyor: {os.path.basename(pdf_path)}")
                    chunks = pdf_processor.process_pdf(pdf_path)
                    vector_store.add_documents(chunks)
                    print(f"[OK] Basarili: {len(chunks)} chunk eklendi\n")
                except Exception as e:
                    print(f"[HATA] {pdf_path} - {str(e)}\n")
            
            print(f"{'='*60}")
            print(f"[HAZIR] Vektor veritabani hazir! {len(vector_store.documents)} dokuman yuklendi.")
            print(f"{'='*60}\n")
        elif vector_store.is_ready():
            print(f"\n[OK] Vektor veritabani zaten hazir ({len(vector_store.documents)} dokuman)\n")

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    technologies: list
    diagram_data: dict
    explanation: str

@app.get("/")
async def root():
    return {"message": "Huawei Cloud Tech Recommender API"}

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """PDF dosyasını yükle ve vektör veritabanına kaydet"""
    try:
        # PDF'i geçici olarak kaydet
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # PDF'i işle
        chunks = pdf_processor.process_pdf(temp_path)
        
        # Vektör veritabanına kaydet
        vector_store.add_documents(chunks)
        
        # Geçici dosyayı sil
        os.remove(temp_path)
        
        return {
            "message": "PDF başarıyla işlendi",
            "chunks_count": len(chunks)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", response_model=QueryResponse)
async def query_technologies(request: QueryRequest):
    """Kullanıcı sorusuna göre teknoloji önerileri al"""
    try:
        result = rag_engine.get_recommendations(request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "vector_store_ready": vector_store.is_ready()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

