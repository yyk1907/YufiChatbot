🇹🇷 Yufi Chatbot
📌 Proje Özeti

Yufi Chatbot, işletme dokümanlarına dayalı olarak gelişmiş yapay zeka desteği sunan bir canlı destek chatbot sistemidir. Google Gemini API ve ChromaDB teknolojilerini kullanarak doküman tabanlı soruları yanıtlama, yeni yüklenen dokümanları otomatik analiz etme ve sürüm güncellemelerini yönetme yeteneklerine sahiptir.

🚀 Özellikler

📚 Doküman yükleme ve otomatik içerik analizi

🤖 Google Gemini API ile akıllı cevap üretimi

🔍 Vektör arama (ChromaDB + SentenceTransformer)

🧠 Sohbet geçmişi takibi

📊 Kullanıcı istatistikleri kaydı

🌐 Web tabanlı admin panel arayüzü

🛠 Kullanılan Teknolojiler
Teknoloji	Açıklama
Python	Backend API
HTTPServer	Sunucu yapısı
Google Gemini API	Yapay zeka modeli
ChromaDB	Vektör veritabanı
SentenceTransformer	Embedding modeli
HTML/CSS/JS	Kullanıcı arayüzü
🔧 Kurulum Adımları

⚠️ **Windows Kullanıcıları İçin Önemli:** PyTorch DLL hatası alıyorsanız [TROUBLESHOOTING.md](TROUBLESHOOTING.md) dosyasına bakın!

1️⃣ Ön Gereksinimler (Windows)
- Python 3.10 (önerilen)
- Microsoft Visual C++ Redistributables 2015-2022 ([İndir](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist))

2️⃣ Gerekli Paketleri Yükleyin

**Seçenek A - requirements.txt ile (Önerilen):**
```bash
pip install -r requirements.txt
```

**Seçenek B - Manuel kurulum:**
```bash
# PyTorch CPU versiyonu (Windows için önerilen)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Diğer paketler
pip install chromadb sentence-transformers google-generativeai PyPDF2 python-docx
```

3️⃣ API Anahtarını Ayarlayın

apiv4.py içinde aşağıdaki satırı değiştirin:

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "PASTE_YOUR_KEY_HERE")
genai.configure(api_key="YOUR_API_KEY")


➡ "PASTE_YOUR_KEY_HERE" ve "YOUR_API_KEY" yerine kendi Gemini API anahtarınızı yazın.

Alternatif (Tavsiye Edilen):
Ortam değişkeni olarak kaydedin:

setx GEMINI_API_KEY "YOUR_API_KEY"

4️⃣ Sunucuyu Başlatın
python apiv4.py

5️⃣ Tarayıcıdan Erişim Sağlayın
http://127.0.0.1:8000

⚠️ **Sorun Giderme:** Hata alıyorsanız [TROUBLESHOOTING.md](TROUBLESHOOTING.md) dosyasını kontrol edin!

📁 Dosya Yapısı
YufiChatbot/
│
├── apiv4.py         # Ana backend dosyası
├── index1.html      # Kullanıcı arayüzü
├── admin1.html      # Admin paneli
├── statistics.json  # Chatbot istatistikleri
├── README.md        # Bu dosya
└── (chroma_db, uploads klasörleri .gitignore ile hariç tutulur)

📞 İletişim
Mail:yusufyigitkfy@gmail.com
Geliştirici: Yusuf Yiğit Kaya
Proje Adı: Yufi Chatbot

🇬🇧 Yufi Chatbot
📌 Project Overview

Yufi Chatbot is an intelligent documentation-based support system built with Google Gemini API and ChromaDB. It can read uploaded documents, generate relevant AI responses, analyze new document versions, and track conversation statistics.

🚀 Features

📂 Document upload & auto version analysis

🤖 AI-powered answers using Google Gemini

🔍 Vector search with ChromaDB & SentenceTransformer

🧠 Session-aware chatbot memory

📊 User statistics tracking

🌐 Web-based admin interface

🛠 Technologies Used
Technology	Purpose
Python	Backend API
HTTPServer	Local hosting
Google Gemini API	AI model
ChromaDB	Vector database
SentenceTransformer	Embedding model
HTML/CSS/JavaScript	Frontend UI
🔧 Installation Steps

⚠️ **Windows Users:** If you encounter PyTorch DLL errors, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)!

1️⃣ Prerequisites (Windows)
- Python 3.10 (recommended)
- Microsoft Visual C++ Redistributables 2015-2022 ([Download](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist))

2️⃣ Install Dependencies

**Option A - Using requirements.txt (Recommended):**
```bash
pip install -r requirements.txt
```

**Option B - Manual installation:**
```bash
# PyTorch CPU version (recommended for Windows)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Other packages
pip install chromadb sentence-transformers google-generativeai PyPDF2 python-docx
```

3️⃣ Configure Your API Key

In apiv4.py, replace:

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "PASTE_YOUR_KEY_HERE")
genai.configure(api_key="YOUR_API_KEY")

4️⃣ Run the Server
python apiv4.py

5️⃣ Access in Browser
http://127.0.0.1:8000

⚠️ **Troubleshooting:** If you encounter errors, check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)!

📁 File Structure
YufiChatbot/
│
├── apiv4.py
├── index1.html
├── admin1.html
├── statistics.json
├── README.md
└── (ignored folders: chroma_db, uploads)

📞 Contact
Mail:yusufyigitkfy@gmail.com
Developer: Yusuf Yiğit Kaya
Project Name: Yufi Chatbot