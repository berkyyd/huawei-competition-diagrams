"""
Huawei Cloud Tech Recommender - Quick Start Script
"""
import uvicorn
import os
import sys

def main():
    print("""
    ===========================================================
       Huawei Cloud Tech Recommender
       RAG Tabanli Teknoloji Oneri Sistemi
    ===========================================================
    
    ONEMLI: .env dosyasinda OPENAI_API_KEY ayarlayin!
    
    Server baslatiliyor...
    Frontend: http://localhost:8000/static/index.html
    API Docs: http://localhost:8000/docs
    
    """)
    
    # Check if .env exists
    if not os.path.exists('.env'):
        print("UYARI: .env dosyasi bulunamadi!")
        print(".env dosyasi olusturun ve OPENAI_API_KEY'i girin.\n")
    
    # Start server
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()

