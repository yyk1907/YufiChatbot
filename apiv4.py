from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from dotenv import load_dotenv
import chromadb
from sentence_transformers import SentenceTransformer
import google.generativeai as genai
from datetime import datetime
import hashlib
import re
from difflib import SequenceMatcher
import cgi
import io

# Load environment variables from .env file
load_dotenv()

DB_PATH = "./chroma_db"
ACTIVE_COLLECTION = "dokumantasyon_active"
PENDING_COLLECTION = "dokumantasyon_pending"
UPLOAD_FOLDER = "./uploads"
PORT = 8000

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is not set. Please check your .env file")

genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel("gemini-2.0-flash-exp")

model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

client = chromadb.PersistentClient(path=os.path.abspath(DB_PATH))

try:
    active_collection = client.get_collection(ACTIVE_COLLECTION)
    print(f"✅ Aktif koleksiyon: {ACTIVE_COLLECTION}")
except Exception:
    active_collection = client.create_collection(ACTIVE_COLLECTION)
    print(f"⚙️ Aktif koleksiyon oluşturuldu: {ACTIVE_COLLECTION}")

try:
    pending_collection = client.get_collection(PENDING_COLLECTION)
    print(f"✅ Bekleyen koleksiyon: {PENDING_COLLECTION}")
except Exception:
    pending_collection = client.create_collection(PENDING_COLLECTION)
    print(f"⚙️ Bekleyen koleksiyon oluşturuldu: {PENDING_COLLECTION}")

chat_sessions = {}

def load_statistics():
    """İstatistikleri yükle"""
    stats_file = "./statistics.json"
    if os.path.exists(stats_file):
        try:
            with open(stats_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        'total_chats': 0,
        'total_questions': 0,
        'satisfaction_ratings': [],
        'unanswered_questions': [],
        'frequent_topics': {}
    }

def save_statistics(stats):
    """İstatistikleri kaydet"""
    stats_file = "./statistics.json"
    try:
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"❌ İstatistik kaydetme hatası: {e}")

def extract_topic(question, answer=""):
    """Sorudan ana konuyu Gemini ile çıkar"""
    try:
        # Hızlı cache için basit keyword kontrolü
        simple_keywords = {
            'müşteri': 'Müşteri İşlemleri',
            'servis': 'Servis Kayıtları',
            'rapor': 'Raporlama',
            'ayar': 'Ayarlar',
            'fatura': 'Faturalama',
            'ödeme': 'Ödeme',
            'kullanıcı': 'Kullanıcı Yönetimi',
            'yedek': 'Yedek Parça',
            'stok': 'Stok Yönetimi',
            'teknisyen': 'Teknisyen İşlemleri'
        }
        
        # Önce basit keyword kontrolü (hız için)
        question_lower = question.lower()
        matched_topics = []
        for keyword, topic in simple_keywords.items():
            if keyword in question_lower:
                matched_topics.append(topic)
        
        # Tek eşleşme varsa direkt döndür
        if len(matched_topics) == 1:
            return matched_topics[0]
        
        # Çoklu eşleşme veya eşleşme yoksa Gemini'ye sor
        prompt = f"""Bu müşteri sorusunu en uygun kategoriye ata.

Soru: {question}
Cevap: {answer[:200] if answer else ""}

Mevcut Kategoriler:
- Müşteri İşlemleri (müşteri ekleme, düzenleme, silme, arama)
- Servis Kayıtları (servis oluşturma, takip, güncelleme, durum)
- Raporlama (rapor alma, excel, istatistik, liste)
- Ayarlar (sistem ayarları, konfigürasyon, tercihler)
- Faturalama (fatura kesme, düzenleme, iptal)
- Ödeme (ödeme alma, takip, tahsilat)
- Kullanıcı Yönetimi (kullanıcı ekleme, yetki, şifre)
- Yedek Parça (stok, parça, envanter)
- Stok Yönetimi (depo, miktar, giriş-çıkış)
- Teknisyen İşlemleri (teknisyen atama, görev)
- Genel Sorular (diğer konular)

SADECE kategori ismini döndür, başka açıklama yapma."""

        response = gemini_model.generate_content(prompt)
        category = (response.text or '').strip()
        
        # Yanıtı temizle
        for valid_category in ['Müşteri İşlemleri', 'Servis Kayıtları', 'Raporlama', 
                               'Ayarlar', 'Faturalama', 'Ödeme', 'Kullanıcı Yönetimi',
                               'Yedek Parça', 'Stok Yönetimi', 'Teknisyen İşlemleri']:
            if valid_category.lower() in category.lower():
                return valid_category
        
        return 'Genel Sorular'
        
    except Exception as e:
        print(f"⚠️ Kategori çıkarma hatası: {e}")
        # Hata durumunda basit keyword ile devam et
        question_lower = question.lower()
        for keyword, topic in simple_keywords.items():
            if keyword in question_lower:
                return topic
        return 'Genel Sorular'

def update_statistics(question, answer, rating=None, is_unanswered=False):
    """İstatistikleri güncelle"""
    stats = load_statistics()
    
    # Toplam soru sayısı
    stats['total_questions'] += 1
    
    # Cevap verilemeyen sorular
    if is_unanswered:
        stats['unanswered_questions'].append({
            'question': question,
            'timestamp': datetime.now().isoformat()
        })
        # Son 100 cevapsız soruyu tut
        if len(stats['unanswered_questions']) > 100:
            stats['unanswered_questions'] = stats['unanswered_questions'][-100:]
    
    # Sık sorulan konular
    topic = extract_topic(question)
    if topic in stats['frequent_topics']:
        stats['frequent_topics'][topic] += 1
    else:
        stats['frequent_topics'][topic] = 1
    
    # Memnuniyet puanı
    if rating is not None:
        stats['satisfaction_ratings'].append({
            'rating': rating,
            'timestamp': datetime.now().isoformat()
        })
        # Son 500 puanı tut
        if len(stats['satisfaction_ratings']) > 500:
            stats['satisfaction_ratings'] = stats['satisfaction_ratings'][-500:]
    
    save_statistics(stats)

def end_chat_session(session_id, rating):
    """Sohbeti bitir ve memnuniyet puanı kaydet"""
    stats = load_statistics()
    stats['total_chats'] += 1
    
    if rating:
        stats['satisfaction_ratings'].append({
            'rating': rating,
            'session_id': session_id,
            'timestamp': datetime.now().isoformat()
        })
    
    save_statistics(stats)
    
    # Session'ı temizle
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    
    return {'success': True, 'message': 'Sohbet sonlandırıldı'}

def read_text_file(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

def read_pdf_file(file_path):
    try:
        import PyPDF2
        text = ''
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text() or ''
                text += page_text + '\n'
        return text.strip() or "PDF içeriği çıkarılamadı."
    except ImportError:
        return "PDF okuma için PyPDF2 yüklü değil: pip install PyPDF2"
    except Exception as e:
        return f"PDF okuma hatası: {str(e)}"

def read_docx_file(file_path):
    try:
        import docx
        doc = docx.Document(file_path)
        parts = []
        for para in doc.paragraphs:
            parts.append(para.text)
        return "\n".join(parts)
    except ImportError:
        return "DOCX okuma için python-docx yüklü değil: pip install python-docx"
    except Exception as e:
        return f"DOCX okuma hatası: {str(e)}"

def extract_file_content(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.txt':
        return read_text_file(file_path)
    elif ext == '.pdf':
        return read_pdf_file(file_path)
    elif ext == '.docx':
        return read_docx_file(file_path)
    else:
        return read_text_file(file_path)

def get_all_active_documents_grouped():
    """Aktif koleksiyondaki tüm dokümanları döküman adına göre grupla"""
    try:
        active_data = active_collection.get(include=['documents', 'metadatas'])
        docs = active_data.get('documents') or []
        metas = active_data.get('metadatas') or []
        
        grouped = {}
        for i, doc in enumerate(docs):
            if i < len(metas):
                meta = metas[i]
                doc_name = meta.get('doc_name', 'Bilinmeyen')
                if doc_name not in grouped:
                    grouped[doc_name] = []
                grouped[doc_name].append(doc)
        
        # Her dokümanın tüm parçalarını birleştir
        combined_docs = {}
        for doc_name, chunks in grouped.items():
            combined_docs[doc_name] = "\n\n".join(chunks)
        
        return combined_docs
    except Exception as e:
        print(f"Doküman getirme hatası: {e}")
        return {}

def analyze_updates_with_gemini(new_content, new_doc_name):
    """Yeni dokümanı mevcut dokümanlarla karşılaştır ve güncellemeleri bul"""
    try:
        active_docs = get_all_active_documents_grouped()
        
        if not active_docs:
            return {
                'success': True,
                'message': 'İlk doküman yükleniyor, karşılaştırma yapılmadı',
                'updates': [],
                'auto_approved': True
            }
        
        # Tüm aktif dokümanları birleştir
        all_active_content = "\n\n---DOKUMAN AYIRICI---\n\n".join(
            [f"[{name}]\n{content}" for name, content in active_docs.items()]
        )
        
        prompt = f"""Sen bir doküman güncelleme analiz asistanısın. Görevin yeni yüklenen dokümanı mevcut dokümanlarla karşılaştırıp güncellemeleri tespit etmek.

MEVCUT DOKÜMANTASYON:
{all_active_content}

YENİ YÜKLENEN DOKÜMAN ({new_doc_name}):
{new_content}

GÖREV:
1. Yeni dokümandaki her güncellemeyi/değişikliği tespit et
2. Her güncelleme için:
   - Hangi konu/özellik güncellendi
   - Eski versiyon neydi
   - Yeni versiyon ne oldu
   - Değişikliğin detaylı açıklaması

ÇIKTI FORMATI (JSON):
{{
  "updates": [
    {{
      "id": 1,
      "title": "Güncelleme başlığı",
      "old_version": "Eski içerik/bilgi",
      "new_version": "Yeni içerik/bilgi",
      "explanation": "Bu güncelleme neden yapıldı, ne değişti detaylı açıklama",
      "section": "Hangi bölüm/özellik güncellendi"
    }}
  ]
}}

ÖNEMLI:
- Sadece GERÇEK güncellemeleri bul (ufak kelime değişiklikleri sayma)
- Menü isimleri, buton isimleri, özellik değişiklikleri, yeni özellikler, kaldırılan özellikler gibi önemli değişiklikleri tespit et
- Her güncellemeyi ayrı bir obje olarak döndür
- Eğer hiç güncelleme yoksa boş array döndür
- Sadece JSON döndür, başka açıklama yazma
"""
        
        response = gemini_model.generate_content(prompt)
        response_text = response.text.strip()
        
        # JSON'ı parse et
        if response_text.startswith('```json'):
            response_text = response_text.split('```json')[1].split('```')[0].strip()
        elif response_text.startswith('```'):
            response_text = response_text.split('```')[1].split('```')[0].strip()
        
        result = json.loads(response_text)
        updates = result.get('updates', [])
        
        print(f"✅ {len(updates)} güncelleme tespit edildi")
        
        return {
            'success': True,
            'updates': updates,
            'total_updates': len(updates),
            'auto_approved': len(updates) == 0
        }
        
    except Exception as e:
        print(f"❌ Gemini analiz hatası: {e}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e),
            'updates': []
        }

def upload_document_to_pending(doc_name, doc_content):
    """Dokümanı pending koleksiyonuna yükle"""
    try:
        chunks = []
        paragraphs = [p for p in doc_content.split('\n\n') if p.strip()]
        doc_id = hashlib.md5(doc_name.encode('utf-8')).hexdigest()[:8]

        for i, para in enumerate(paragraphs):
            chunks.append({
                'text': para.strip(),
                'metadata': {
                    'doc_name': doc_name,
                    'doc_id': doc_id,
                    'chunk_id': i,
                    'uploaded_at': datetime.now().isoformat()
                }
            })

        # Pending'e ekle
        for chunk in chunks:
            emb = model.encode(chunk['text']).tolist()
            chunk_id = f"{chunk['metadata']['doc_id']}_{chunk['metadata']['chunk_id']}"
            try:
                pending_collection.delete(ids=[chunk_id])
            except Exception:
                pass
            pending_collection.add(
                ids=[chunk_id],
                embeddings=[emb],
                documents=[chunk['text']],
                metadatas=[chunk['metadata']]
            )

        return {'success': True, 'total_chunks': len(chunks), 'doc_id': doc_id}
    except Exception as e:
        print(f"❌ Pending yükleme hatası: {e}")
        return {'success': False, 'error': str(e)}

def apply_update(update_id, doc_id, use_new):
    """Tek bir güncellemeyi uygula veya reddet"""
    try:
        if use_new:
            # Pending'deki dokümanı aktif koleksiyona taşı
            pdata = pending_collection.get(include=['documents', 'metadatas'])
            ids_list = pdata.get('ids') or []
            docs_list = pdata.get('documents') or []
            metas_list = pdata.get('metadatas') or []
            
            moved_count = 0
            for i, meta in enumerate(metas_list):
                if meta.get('doc_id') == doc_id:
                    chunk_id = ids_list[i]
                    doc = docs_list[i]
                    emb = model.encode(doc).tolist()
                    
                    # Aktif koleksiyona ekle
                    try:
                        active_collection.delete(ids=[chunk_id])
                    except Exception:
                        pass
                    active_collection.add(
                        ids=[chunk_id],
                        embeddings=[emb],
                        documents=[doc],
                        metadatas=[meta]
                    )
                    moved_count += 1
            
            # Pending'den sil
            for i, meta in enumerate(metas_list):
                if meta.get('doc_id') == doc_id:
                    try:
                        pending_collection.delete(ids=[ids_list[i]])
                    except Exception:
                        pass
            
            return {'success': True, 'message': f'Yeni versiyon uygulandı ({moved_count} parça)', 'action': 'new'}
        else:
            # Eski versiyonu koru, pending'deki dokümanı sil
            pdata = pending_collection.get(include=['metadatas'])
            ids_list = pdata.get('ids') or []
            metas_list = pdata.get('metadatas') or []
            
            deleted_count = 0
            for i, meta in enumerate(metas_list):
                if meta.get('doc_id') == doc_id:
                    try:
                        pending_collection.delete(ids=[ids_list[i]])
                        deleted_count += 1
                    except Exception:
                        pass
            
            return {'success': True, 'message': f'Eski versiyon korundu ({deleted_count} parça silindi)', 'action': 'old'}
        
    except Exception as e:
        print(f"❌ Güncelleme uygulama hatası: {e}")
        return {'success': False, 'error': str(e)}

def delete_document(doc_id, from_active=True):
    """Doküman sil"""
    try:
        collection = active_collection if from_active else pending_collection
        data = collection.get(include=['metadatas'])
        ids_list = data.get('ids') or []
        metas_list = data.get('metadatas') or []

        ids_to_delete = [
            ids_list[i] for i, meta in enumerate(metas_list)
            if (meta or {}).get('doc_id') == doc_id
        ]

        deleted = 0
        for _id in ids_to_delete:
            try:
                collection.delete(ids=[_id])
                deleted += 1
            except Exception:
                pass

        if deleted:
            print(f"✅ {deleted} chunk silindi")
            return {'success': True, 'deleted_count': deleted}
        else:
            return {'success': False, 'message': 'Doküman bulunamadı'}

    except Exception as e:
        print(f"❌ Silme hatası: {e}")
        return {'success': False, 'error': str(e)}

def akilli_arama(soru, collection, model):
    """Embedding + keyword arama"""
    try:
        emb = model.encode(soru).tolist()
    except Exception:
        emb = None

    final_docs = []

    try:
        if emb is not None:
            embedding_sonuc = collection.query(
                query_embeddings=[emb],
                n_results=10
            )
            for doc in (embedding_sonuc.get('documents') or [[]])[0][:3]:
                if doc and doc not in final_docs:
                    final_docs.append(doc)
    except Exception:
        pass

    try:
        tum_veriler = collection.get(include=['documents', 'metadatas'])
        docs = tum_veriler.get('documents') or []
        metas = tum_veriler.get('metadatas') or []
    except Exception:
        docs, metas = [], []

    stopwords = ['nasıl', 'nedir', 'ne', 'bu', 'şu', 'o', 'bir', 'mi', 'mı', 'mu', 'mü']
    keywords = [k.lower() for k in soru.split() if k.lower() not in stopwords and len(k) > 2]

    keyword_skorlar = []
    for i, doc in enumerate(docs):
        doc_lower = (doc or '').lower()
        skor = 0
        for keyword in keywords:
            if keyword in doc_lower:
                skor += doc_lower.count(keyword)
        if skor > 0:
            keyword_skorlar.append((i, skor, doc, metas[i] if i < len(metas) else {}))

    keyword_skorlar.sort(key=lambda x: x[1], reverse=True)
    for _, _, doc, _ in keyword_skorlar[:3]:
        if doc and doc not in final_docs and len(final_docs) < 5:
            final_docs.append(doc)

    return '\n\n---\n\n'.join(final_docs)

class MyHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        if '/favicon.ico' not in str(args):
            print(f"📡 {format % args}")

    def _set_headers(self, content_type="application/json"):
        self.send_response(200)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers()

    def do_GET(self):
        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return

        if self.path == '/':
            self._set_headers()
            info = {
                'status': 'running',
                'message': 'Chatbot API çalışıyor'
            }
            self.wfile.write(json.dumps(info, ensure_ascii=False).encode('utf-8'))
            return

        if self.path == '/api/documents':
            try:
                active_data = active_collection.get(include=['documents', 'metadatas'])
                docs = active_data.get('documents') or []
                metas = active_data.get('metadatas') or []
                ids = active_data.get('ids') or []  # ids otomatik döner ama include'a eklemeye gerek yok

                # Döküman adına göre grupla
                grouped = {}
                for i, doc in enumerate(docs):
                    if i < len(metas):
                        meta = metas[i]
                        doc_name = meta.get('doc_name', 'Bilinmeyen')
                        doc_id = meta.get('doc_id', '')
                        
                        if doc_id not in grouped:
                            grouped[doc_id] = {
                                'doc_id': doc_id,
                                'doc_name': doc_name,
                                'chunks': [],
                                'uploaded_at': meta.get('uploaded_at', '')
                            }
                        grouped[doc_id]['chunks'].append({
                            'id': ids[i] if i < len(ids) else None,
                            'text': doc,
                            'metadata': meta
                        })

                docs_list = list(grouped.values())
                self._set_headers()
                self.wfile.write(json.dumps({'documents': docs_list}, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                print(f"❌ Doküman listesi hatası: {e}")
                import traceback
                traceback.print_exc()
                self._set_headers()
                self.wfile.write(json.dumps({'error': str(e), 'documents': []}).encode('utf-8'))
            return

        if self.path == '/api/statistics':
            try:
                stats = load_statistics()
                self._set_headers()
                self.wfile.write(json.dumps(stats, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                print(f"❌ İstatistik yükleme hatası: {e}")
                self._set_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        self.send_error(404)

    def do_POST(self):
        # Chatbot sorgusu
        if self.path == '/sor':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)

            try:
                data = json.loads(body.decode('utf-8'))
                soru = (data.get('soru') or '').strip()
                session_id = data.get('session_id', 'default').strip() or 'default'

                print(f"💬 Soru: {soru}")

                if session_id not in chat_sessions:
                    chat_sessions[session_id] = []

                context_text = akilli_arama(soru, active_collection, model)

                gecmis = ''
                if chat_sessions[session_id]:
                    gecmis = '\n\nÖnceki Konuşma:\n'
                    for msg in chat_sessions[session_id][-4:]:
                        gecmis += f"Kullanıcı: {msg['soru']}\nAsistan: {msg['cevap']}\n\n"

                prompt = f"""Sen Work Online Servis DMS için canlı destek uzmanısın.
KURALLAR:
- Dokümantasyondaki bilgilere göre cevap ver
- Önceki konuşmayı hatırla
- Adım adım anlat
- Cevabını bilmediğin sorularda veya kullanıcı isterse kullanıcıyı canlı yardıma bağla
{gecmis}

Kullanım Kılavuzu:
{context_text}

Kullanıcı: {soru}

Asistan:"""

                try:
                    response = gemini_model.generate_content(prompt)
                    cevap = (response.text or '').strip()
                    
                    # Cevap verilemeyen durumları tespit et
                    is_unanswered = False
                    if any(phrase in cevap.lower() for phrase in [
                        'bilgim yok', 'bilmiyorum', 'cevap veremiyorum',
                        'emin değilim', 'bulamadım', 'yok'
                    ]):
                        is_unanswered = True
                    
                    # İstatistikleri güncelle
                    update_statistics(soru, cevap, is_unanswered=is_unanswered)
                    
                except Exception as e:
                    err = str(e)
                    print(f"LLM hata: {err}")
                    cevap = "Şu anda cevap üretirken bir sorun oluştu. Biraz sonra tekrar dener misin?"

                chat_sessions[session_id].append({
                    'soru': soru,
                    'cevap': cevap,
                    'zaman': datetime.now().isoformat()
                })
                if len(chat_sessions[session_id]) > 10:
                    chat_sessions[session_id] = chat_sessions[session_id][-10:]

                print("✅ Cevap verildi\n")

                self._set_headers()
                self.wfile.write(json.dumps({'cevap': cevap}, ensure_ascii=False).encode('utf-8'))

            except Exception as e:
                print(f"❌ Hata: {str(e)}")
                self._set_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        # Doküman yükleme ve analiz
        if self.path == '/api/upload':
            try:
                content_type = self.headers.get('Content-Type', '')

                if 'multipart/form-data' in content_type:
                    form = cgi.FieldStorage(
                        fp=self.rfile,
                        headers=self.headers,
                        environ={'REQUEST_METHOD': 'POST', 'CONTENT_TYPE': content_type}
                    )

                    if 'file' in form:
                        file_item = form['file']
                        if file_item.filename:
                            filename = os.path.basename(file_item.filename)
                            filepath = os.path.join(UPLOAD_FOLDER, filename)

                            with open(filepath, 'wb') as f:
                                f.write(file_item.file.read())

                            print(f"📁 Dosya kaydedildi: {filename}")

                            # Dosya içeriğini çıkar
                            content = extract_file_content(filepath)
                            
                            # Önce pending'e yükle
                            upload_result = upload_document_to_pending(filename, content)
                            
                            if not upload_result['success']:
                                self._set_headers()
                                self.wfile.write(json.dumps(upload_result, ensure_ascii=False).encode('utf-8'))
                                return
                            
                            # Gemini ile analiz et
                            analysis = analyze_updates_with_gemini(content, filename)
                            
                            result = {
                                'success': True,
                                'doc_id': upload_result['doc_id'],
                                'doc_name': filename,
                                'updates': analysis.get('updates', []),
                                'total_updates': analysis.get('total_updates', 0),
                                'auto_approved': analysis.get('auto_approved', False),
                                'message': 'Doküman analiz edildi'
                            }
                            
                            self._set_headers()
                            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
                        else:
                            self._set_headers()
                            self.wfile.write(json.dumps({
                                'success': False,
                                'error': 'Dosya bulunamadı'
                            }, ensure_ascii=False).encode('utf-8'))
                    else:
                        self._set_headers()
                        self.wfile.write(json.dumps({
                            'success': False,
                            'error': 'file parametresi bulunamadı'
                        }, ensure_ascii=False).encode('utf-8'))

            except Exception as e:
                print(f"❌ Upload hatası: {e}")
                import traceback
                traceback.print_exc()
                self._set_headers()
                self.wfile.write(json.dumps({'success': False, 'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        # Güncelleme uygula
        if self.path == '/api/apply-update':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode('utf-8'))
                result = apply_update(
                    int(data['update_id']),
                    data['doc_id'],
                    bool(data['use_new'])
                )
                self._set_headers()
                self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                print(f"❌ Uygulama hatası: {e}")
                self._set_headers()
                self.wfile.write(json.dumps({'success': False, 'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        # Doküman sil
        if self.path == '/api/delete':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode('utf-8'))
                result = delete_document(data['doc_id'], from_active=True)
                self._set_headers()
                self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self._set_headers()
                self.wfile.write(json.dumps({'success': False, 'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        # Sohbeti bitir
        if self.path == '/api/end-chat':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode('utf-8'))
                session_id = data.get('session_id', 'default')
                rating = data.get('rating')
                print(f"📊 Sohbet bitiriliyor: Session={session_id}, Rating={rating}")
                result = end_chat_session(session_id, rating)
                self._set_headers()
                self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
                print(f"✅ Sohbet sonlandırıldı")
            except Exception as e:
                print(f"❌ Sohbet bitirme hatası: {e}")
                import traceback
                traceback.print_exc()
                self._set_headers()
                self.wfile.write(json.dumps({'success': False, 'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        self.send_error(404)

def run():
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, MyHandler)
    print(f"🔗 API Adresi: http://127.0.0.1:{PORT}")
    httpd.serve_forever()

if __name__ == '__main__':
    run()