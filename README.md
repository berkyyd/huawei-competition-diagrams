# 🚀 Huawei Cloud Tech Recommender

RAG (Retrieval Augmented Generation) tabanlı Huawei Cloud teknoloji öneri sistemi. Kullanıcıların projelerine uygun teknolojileri öneren ve görsel mimari diyagram oluşturan akıllı asistan.

## ✨ Özellikler

- 📄 **PDF İşleme**: Huawei Cloud teknoloji dokümanlarını otomatik işleme
- 🔍 **FAISS Vektör Arama**: Semantik arama ile ilgili teknolojileri bulma
- 🤖 **OpenAI Entegrasyonu**: GPT-4 ile akıllı teknoloji önerileri
- 📊 **İnteraktif Diyagram**: vis-network ile görsel mimari diyagramlar
- 🎨 **Modern UI**: Responsive ve kullanıcı dostu arayüz

## 🛠️ Teknolojiler

### Backend
- **FastAPI**: Modern Python web framework
- **FAISS**: Facebook AI Similarity Search (vektör veritabanı)
- **OpenAI API**: Embeddings ve GPT-4
- **PyPDF2**: PDF işleme
- **LangChain**: RAG pipeline

### Frontend
- **HTML/CSS/JavaScript**: Modern web teknolojileri
- **vis-network**: İnteraktif graf görselleştirme
- **Gradient UI**: Güzel ve modern tasarım

## 📦 Kurulum

### 1. Gereksinimleri Yükle

```bash
pip install -r requirements.txt
```

### 2. Environment Ayarları

`.env` dosyası oluşturun:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Klasör Yapısı

```
competition-deneme-cursor/
├── backend/
│   ├── main.py
│   └── services/
│       ├── pdf_processor.py
│       ├── vector_store.py
│       └── rag_engine.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── data/
│   └── huawei.pdf
├── run.py
├── requirements.txt
└── .env
```

## 🚀 Çalıştırma

### Hızlı Başlangıç

```bash
python run.py
```

veya

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend'e Eriş

Tarayıcıda açın:
```
http://localhost:8000/static/index.html
```

## 📖 Kullanım

1. **PDF Yükle**: Huawei Cloud teknolojileri PDF'ini yükleyin
2. **Proje Tanımla**: Projenizi detaylıca açıklayın
3. **Teknoloji Öner**: Sistem size uygun teknolojileri önerir
4. **Diyagram İncele**: İnteraktif mimari diyagramı keşfedin

## 🎯 Örnek Sorgular

```
E-ticaret platformu için yüksek performanslı, ölçeklenebilir bir altyapı kuruyorum. 
Ödeme sistemi, ürün kataloğu, kullanıcı yönetimi ve real-time bildirimler olacak.
```

```
IoT cihazlarından gelen verileri işleyen ve ML ile analiz eden bir sistem kurmalıyım.
Saniyede 10.000 event işleyebilmeli ve real-time dashboard olmalı.
```

## 🔧 API Endpoints

- `POST /upload-pdf`: PDF dosyası yükle
- `POST /query`: Teknoloji önerisi al
- `GET /health`: Sistem durumu kontrolü

## 🎨 Diyagram Özellikleri

- **Kategoriye Göre Renklendirme**: Her teknoloji kategorisi farklı renk
- **İnteraktif**: Zoom, pan, drag desteği
- **İlişki Gösterimi**: Teknolojiler arası bağlantılar
- **Tooltip**: Detaylı teknoloji bilgileri

## 🔐 Güvenlik

- API anahtarları `.env` dosyasında
- `.gitignore` ile hassas dosyalar korunur
- CORS yapılandırması

## 📝 Lisans

MIT

## 🤝 Katkıda Bulunma

Pull request'ler memnuniyetle karşılanır!

## 📧 İletişim

Sorularınız için issue açabilirsiniz.

