import faiss
import numpy as np
from openai import OpenAI
from typing import List, Dict
import pickle
import os

class VectorStore:
    def __init__(self, api_key: str, dimension: int = 1536):
        if not api_key or api_key == "your_openai_api_key_here":
            print("\n" + "="*60)
            print("HATA: OpenAI API key ayarlanmamis!")
            print("="*60)
            print("\n.env dosyasini duzenleyin:")
            print("OPENAI_API_KEY=sk-your-actual-key-here")
            print("\n" + "="*60 + "\n")
            raise ValueError("OpenAI API key gerekli!")
        
        self.client = OpenAI(api_key=api_key)
        self.dimension = dimension
        self.index = None
        self.documents = []
        self.index_path = "faiss_index.bin"
        self.docs_path = "documents.pkl"
        
        # Varsa önceki index'i yükle
        self._load_index()
    
    def _get_embedding(self, text: str) -> np.ndarray:
        """OpenAI ile embedding oluştur"""
        response = self.client.embeddings.create(
            model="text-embedding-ada-002",
            input=text
        )
        return np.array(response.data[0].embedding, dtype=np.float32)
    
    def add_documents(self, documents: List[Dict[str, str]]):
        """Dokümanları vektör veritabanına ekle"""
        # Yeni index oluştur
        if self.index is None:
            self.index = faiss.IndexFlatL2(self.dimension)
        
        vectors = []
        for doc in documents:
            embedding = self._get_embedding(doc["text"])
            vectors.append(embedding)
            self.documents.append(doc)
        
        # FAISS index'e ekle
        vectors_array = np.array(vectors).astype('float32')
        self.index.add(vectors_array)
        
        # Index'i kaydet
        self._save_index()
    
    def search(self, query: str, k: int = 5) -> List[Dict]:
        """Sorguya en yakın dokümanları bul"""
        if self.index is None or len(self.documents) == 0:
            return []
        
        # Query embedding'i oluştur
        query_embedding = self._get_embedding(query)
        query_vector = np.array([query_embedding]).astype('float32')
        
        # FAISS ile ara
        distances, indices = self.index.search(query_vector, min(k, len(self.documents)))
        
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.documents):
                results.append({
                    "document": self.documents[idx],
                    "score": float(distance)
                })
        
        return results
    
    def _save_index(self):
        """Index ve dokümanları kaydet"""
        if self.index is not None:
            faiss.write_index(self.index, self.index_path)
        with open(self.docs_path, 'wb') as f:
            pickle.dump(self.documents, f)
    
    def _load_index(self):
        """Kaydedilmiş index'i yükle"""
        try:
            if os.path.exists(self.index_path):
                self.index = faiss.read_index(self.index_path)
            if os.path.exists(self.docs_path):
                with open(self.docs_path, 'rb') as f:
                    self.documents = pickle.load(f)
        except Exception as e:
            print(f"Index yüklenirken hata: {e}")
            self.index = None
            self.documents = []
    
    def is_ready(self) -> bool:
        """Veritabanı hazır mı?"""
        return self.index is not None and len(self.documents) > 0

