from PyPDF2 import PdfReader
import re
from typing import List, Dict

class PDFProcessor:
    def __init__(self, chunk_size: int = 500):
        self.chunk_size = chunk_size
    
    def process_pdf(self, pdf_path: str) -> List[Dict[str, str]]:
        """PDF'i oku ve chunk'lara böl"""
        reader = PdfReader(pdf_path)
        text = ""
        
        # Tüm sayfaları oku
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        # Teknolojileri ve açıklamalarını ayıkla
        chunks = self._extract_technologies(text)
        
        return chunks
    
    def _extract_technologies(self, text: str) -> List[Dict[str, str]]:
        """Teknolojileri ve açıklamalarını ayıkla"""
        chunks = []
        
        # Basit bir parsing: paragrafları ayır
        paragraphs = text.split('\n\n')
        
        current_chunk = ""
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # Teknoloji adı pattern'i (büyük harfler, kısaltmalar vs.)
            # Her paragrafı ayrı bir chunk olarak ekle
            if len(para) > 50:  # Minimum uzunluk kontrolü
                chunks.append({
                    "text": para,
                    "metadata": {"source": "pdf"}
                })
            else:
                # Kısa paragrafları birleştir
                current_chunk += " " + para
                if len(current_chunk) > self.chunk_size:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "metadata": {"source": "pdf"}
                    })
                    current_chunk = ""
        
        # Kalan chunk'ı ekle
        if current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "metadata": {"source": "pdf"}
            })
        
        return chunks
    
    def _smart_chunk(self, text: str) -> List[str]:
        """Metni akıllıca chunk'lara böl"""
        # Cümlelere ayır
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= self.chunk_size:
                current_chunk += " " + sentence
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks

