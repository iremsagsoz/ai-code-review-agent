# Code Review Assistant - Modül Dokümantasyonu

## 📋 Proje Genel Bakış

**Code Review Assistant**, Python kodlarını AI destekli analiz eden bir web uygulamasıdır. Google Gemini API kullanarak kod kalitesi, güvenlik ve performans analizi yapar.

### 🏗️ Mimari Yapı
```
code-review-assistant/
├── app/                    # Ana uygulama paketi
│   ├── __init__.py        # Paket tanımlaması
│   ├── main.py            # FastAPI uygulaması ve endpoint'ler
│   ├── analyzer.py        # Kod analiz motoru
│   ├── models.py          # Pydantic veri modelleri
│   ├── storage.py         # Veri saklama ve yönetimi
│   └── templates/         # HTML şablonları
├── tests/                 # Unit testler
├── Dockerfile             # Docker konfigürasyonu
├── requirements.txt       # Python bağımlılıkları
└── README.md             # Proje dokümantasyonu
```

---

## 🔧 Modül Detayları

### 1. `app.main` - Ana Uygulama Modülü

**Dosya:** `app/main.py`  
**Amaç:** FastAPI web uygulaması ve REST API endpoint'leri

#### Sınıflar ve Fonksiyonlar

##### `app` (FastAPI Instance)
```python
app = FastAPI(
    title="Kod Analiz Asistanı",
    description="Python kodlarını AI destekli analiz eden web uygulaması",
    version="1.0.0"
)
```

##### `index(request: Request) -> HTMLResponse`
**Endpoint:** `GET /`  
**Amaç:** Ana sayfa - kod yükleme arayüzü  
**Parametreler:**
- `request`: FastAPI Request objesi

**Dönüş:** HTML template response

##### `analyze_file(file: UploadFile) -> AnalysisResponse`
**Endpoint:** `POST /analyze`  
**Amaç:** Yüklenen Python dosyasını analiz eder

**Parametreler:**
- `file`: Yüklenecek Python dosyası (UploadFile)

**Dönüş:** `AnalysisResponse` - Analiz sonucu

**İşlem Adımları:**
1. Dosya türü kontrolü (.py uzantısı)
2. Dosya boyutu kontrolü (5MB limit)
3. Dosya içeriği okuma
4. Kod analizi (`analyze_code` fonksiyonu)
5. Sonucu kaydetme (`storage.save_analysis`)
6. Response döndürme

**Hata Durumları:**
- Dosya türü uygun değil
- Dosya boyutu limit aşımı
- Boş dosya
- Analiz hatası

##### `get_history() -> List[Dict]`
**Endpoint:** `GET /history`  
**Amaç:** Analiz geçmişini getirir  
**Dönüş:** Son 20 analiz kaydı

##### `get_analysis_by_id(analysis_id: int) -> Dict`
**Endpoint:** `GET /history/{analysis_id}`  
**Amaç:** ID'ye göre analiz kaydını getirir  
**Parametreler:**
- `analysis_id`: Analiz ID'si (int)

**Dönüş:** Analiz kaydı veya 404 hatası

##### `delete_analysis(analysis_id: int) -> Dict`
**Endpoint:** `DELETE /history/{analysis_id}`  
**Amaç:** Analiz kaydını siler  
**Parametreler:**
- `analysis_id`: Silinecek analiz ID'si (int)

**Dönüş:** Başarı mesajı veya hata

##### `get_statistics() -> Dict`
**Endpoint:** `GET /statistics`  
**Amaç:** Analiz istatistiklerini getirir  
**Dönüş:** İstatistik verileri

##### `health_check() -> Dict`
**Endpoint:** `GET /health`  
**Amaç:** Sağlık kontrolü  
**Dönüş:** Servis durumu

---

### 2. `app.analyzer` - Kod Analiz Modülü

**Dosya:** `app/analyzer.py`  
**Amaç:** Google Gemini API kullanarak kod analizi

#### Sınıflar

##### `CodeAnalyzer`
**Amaç:** Kod analizi işlemlerini yönetir

###### Constructor
```python
def __init__(self, api_key: Optional[str] = None)
```
**Parametreler:**
- `api_key`: Gemini API anahtarı (opsiyonel, env'den alınır)

**İşlemler:**
- API key kontrolü
- Gemini API konfigürasyonu
- Model başlatma (`gemini-1.5-pro`)

###### `analyze_code(code: str, filename: str = "unknown.py") -> AnalysisResult`
**Amaç:** Verilen kodu analiz eder

**Parametreler:**
- `code`: Analiz edilecek kod (str)
- `filename`: Dosya adı (str, opsiyonel)

**Dönüş:** `AnalysisResult` - Analiz sonuçları

**İşlem Adımları:**
1. Analiz prompt'u oluşturma
2. Gemini API'ye istek gönderme
3. Yanıtı parse etme
4. Sonuç döndürme

###### `_create_analysis_prompt(code: str, filename: str) -> str`
**Amaç:** Analiz için prompt oluşturur

**Prompt Yapısı:**
- ÖZET: Kodun genel amacı ve yapısı
- ÖNERİLER: İyileştirme önerileri
- SORUNLAR: Tespit edilen hatalar
- GÜVENLİK ENDİŞELERİ: Güvenlik açıkları

###### `_parse_analysis_response(response_text: str) -> AnalysisResult`
**Amaç:** Gemini API yanıtını parse eder

**Parse İşlemi:**
- Yanıtı bölümlere ayırma
- Her bölümü ilgili alana atama
- Hata durumunda fallback mekanizması

#### Yardımcı Fonksiyonlar

##### `analyze_code(code: str, filename: str = "unknown.py") -> AnalysisResult`
**Amaç:** Kod analizi için yardımcı fonksiyon  
**Kullanım:** `CodeAnalyzer` instance'ı oluşturup analiz yapar

---

### 3. `app.models` - Veri Modelleri

**Dosya:** `app/models.py`  
**Amaç:** Pydantic veri modelleri tanımları

#### Sınıflar

##### `AnalysisResult`
**Amaç:** Kod analiz sonuçlarını temsil eder

**Alanlar:**
- `summary: str` - Analiz özeti
- `suggestions: List[str]` - İyileştirme önerileri
- `issues: List[str]` - Tespit edilen sorunlar
- `security_concerns: List[str]` - Güvenlik endişeleri
- `timestamp: datetime` - Analiz zamanı

##### `CodeAnalysisRequest`
**Amaç:** Kod analiz isteğini temsil eder

**Alanlar:**
- `filename: str` - Dosya adı
- `content: str` - Kod içeriği

##### `AnalysisResponse`
**Amaç:** API yanıtını temsil eder

**Alanlar:**
- `success: bool` - İşlem başarılı mı?
- `result: Optional[AnalysisResult]` - Analiz sonucu
- `error: Optional[str]` - Hata mesajı

---

### 4. `app.storage` - Veri Saklama Modülü

**Dosya:** `app/storage.py`  
**Amaç:** Analiz geçmişini JSON dosyasında saklama

#### Sınıflar

##### `AnalysisStorage`
**Amaç:** Analiz verilerini yönetir

###### Constructor
```python
def __init__(self, storage_file: str = "analysis_history.json")
```
**Parametreler:**
- `storage_file`: JSON dosya yolu (str)

**İşlemler:**
- Storage dosyası kontrolü
- Gerekirse dosya oluşturma

###### `save_analysis(filename: str, code: str, result: AnalysisResult) -> bool`
**Amaç:** Analiz sonucunu kaydeder

**Parametreler:**
- `filename`: Dosya adı (str)
- `code`: Kod içeriği (str)
- `result`: Analiz sonucu (AnalysisResult)

**Dönüş:** Kaydetme başarılı mı? (bool)

**Kayıt Yapısı:**
```json
{
  "id": 1,
  "filename": "example.py",
  "code": "# kod içeriği",
  "result": {
    "summary": "Analiz özeti",
    "suggestions": ["öneri1", "öneri2"],
    "issues": ["sorun1", "sorun2"],
    "security_concerns": ["güvenlik1"],
    "timestamp": "2024-01-01T12:00:00"
  },
  "created_at": "2024-01-01T12:00:00"
}
```

###### `get_analysis_by_id(analysis_id: int) -> Optional[Dict[str, Any]]`
**Amaç:** ID'ye göre analiz kaydını getirir

**Parametreler:**
- `analysis_id`: Analiz ID'si (int)

**Dönüş:** Analiz kaydı veya None

###### `get_recent_analyses(limit: int = 10) -> List[Dict[str, Any]]`
**Amaç:** Son analizleri getirir

**Parametreler:**
- `limit`: Maksimum kayıt sayısı (int)

**Dönüş:** Son analizler listesi

###### `delete_analysis(analysis_id: int) -> bool`
**Amaç:** Analiz kaydını siler

**Parametreler:**
- `analysis_id`: Silinecek analiz ID'si (int)

**Dönüş:** Silme başarılı mı? (bool)

###### `clear_all_analyses() -> bool`
**Amaç:** Tüm analiz geçmişini temizler

**Dönüş:** Temizleme başarılı mı? (bool)

###### `get_statistics() -> Dict[str, Any]`
**Amaç:** Analiz istatistiklerini hesaplar

**Dönüş:** İstatistik verileri
```json
{
  "total_analyses": 10,
  "total_issues": 25,
  "total_suggestions": 30,
  "total_security_concerns": 5,
  "average_issues_per_analysis": 2.5,
  "average_suggestions_per_analysis": 3.0
}
```

#### Yardımcı Metodlar

##### `_ensure_storage_file_exists()`
**Amaç:** Storage dosyasının varlığını kontrol eder

##### `_load_analyses() -> List[Dict[str, Any]]`
**Amaç:** JSON dosyasından analizleri yükler

##### `_save_analyses(analyses: List[Dict[str, Any]])`
**Amaç:** Analizleri JSON dosyasına kaydeder

---

## 🔌 API Endpoint'leri

### REST API Endpoint'leri

| Method | Endpoint | Açıklama | Parametreler | Dönüş |
|--------|----------|----------|--------------|-------|
| GET | `/` | Ana sayfa | - | HTML |
| POST | `/analyze` | Kod analizi | `file` (UploadFile) | AnalysisResponse |
| GET | `/history` | Analiz geçmişi | - | List[Dict] |
| GET | `/history/{id}` | ID'ye göre analiz | `id` (int) | Dict |
| DELETE | `/history/{id}` | Analiz silme | `id` (int) | Dict |
| GET | `/statistics` | İstatistikler | - | Dict |
| GET | `/health` | Sağlık kontrolü | - | Dict |

### Request/Response Örnekleri

#### POST /analyze
**Request:**
```http
POST /analyze
Content-Type: multipart/form-data

file: example.py
```

**Response:**
```json
{
  "success": true,
  "result": {
    "summary": "Bu kod bir hesap makinesi uygulamasıdır...",
    "suggestions": [
      "Hata yönetimi ekleyin",
      "Input validasyonu yapın"
    ],
    "issues": [
      "Division by zero kontrolü eksik"
    ],
    "security_concerns": [
      "Input sanitization gerekli"
    ],
    "timestamp": "2024-01-01T12:00:00"
  }
}
```

#### GET /history
**Response:**
```json
[
  {
    "id": 1,
    "filename": "example.py",
    "created_at": "2024-01-01T12:00:00",
    "result": {
      "summary": "Kod özeti...",
      "suggestions": ["öneri1"],
      "issues": ["sorun1"],
      "security_concerns": ["güvenlik1"],
      "timestamp": "2024-01-01T12:00:00"
    }
  }
]
```

---

## 🛠️ Konfigürasyon

### Environment Variables

| Değişken | Açıklama | Varsayılan | Gerekli |
|----------|----------|------------|---------|
| `GEMINI_API_KEY` | Google Gemini API anahtarı | - | ✅ |
| `STORAGE_FILE` | Analiz geçmişi dosyası | `analysis_history.json` | ❌ |
| `HOST` | Sunucu host adresi | `0.0.0.0` | ❌ |
| `PORT` | Sunucu portu | `8000` | ❌ |
| `LOG_LEVEL` | Log seviyesi | `INFO` | ❌ |

### Örnek .env Dosyası
```env
# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Storage Configuration
STORAGE_FILE=analysis_history.json

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Logging Configuration
LOG_LEVEL=INFO
```

---

## 🧪 Test Yapısı

### Test Dosyaları

| Dosya | Açıklama | Test Sayısı |
|-------|----------|-------------|
| `tests/test_analyzer.py` | Analyzer modülü testleri | 15 |
| `tests/test_main.py` | Main endpoint testleri | 12 |
| `tests/test_storage.py` | Storage modülü testleri | 20 |

### Test Çalıştırma
```bash
# Tüm testler
python -m pytest tests/ -v

# Belirli test dosyası
python -m pytest tests/test_analyzer.py -v

# Coverage ile
python -m pytest tests/ --cov=app
```

---

## 🐳 Docker Desteği

### Dockerfile
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Komutları
```bash
# Image oluşturma
docker build -t code-review-assistant .

# Container çalıştırma
docker run -p 8000:8000 -e GEMINI_API_KEY="your-key" code-review-assistant

# Arka planda çalıştırma
docker run -d -p 8000:8000 -e GEMINI_API_KEY="your-key" code-review-assistant
```

---

## 📊 Performans ve Limitler

### Dosya Limitleri
- **Maksimum dosya boyutu:** 5MB
- **Desteklenen format:** .py (Python)
- **Encoding:** UTF-8

### API Limitleri
- **Gemini API:** Ücretsiz tier limitleri
- **Dakikalık istek:** 60 istek/dakika
- **Günlük istek:** 15 istek/gün
- **Token limiti:** Dakikalık token sınırı

### Storage Limitleri
- **JSON dosya boyutu:** Sınırsız (disk alanına bağlı)
- **Analiz kaydı:** Sınırsız
- **Dosya yolu:** `analysis_history.json`

---

## 🔒 Güvenlik

### Güvenlik Önlemleri
1. **Dosya türü kontrolü:** Sadece .py dosyaları
2. **Dosya boyutu sınırı:** 5MB maksimum
3. **Input sanitization:** Kod içeriği kontrolü
4. **Error handling:** Hata mesajlarında hassas bilgi sızıntısı yok
5. **API key güvenliği:** Environment variable kullanımı

### Güvenlik Önerileri
- API key'i güvenli şekilde saklayın
- Production'da HTTPS kullanın
- Rate limiting ekleyin
- Input validation güçlendirin

---

## 🚀 Deployment

### Lokal Çalıştırma
```bash
# Sanal ortam oluşturma
python3 -m venv venv
source venv/bin/activate

# Bağımlılıkları yükleme
pip install -r requirements.txt

# Uygulamayı başlatma
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Deployment
```bash
# Gunicorn ile
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Docker ile
docker run -d -p 8000:8000 -e GEMINI_API_KEY="key" code-review-assistant
```

---

## 📝 Logging

### Log Seviyeleri
- **INFO:** Genel bilgiler
- **ERROR:** Hata mesajları
- **WARNING:** Uyarılar

### Log Formatı
```
INFO:app.main:Analiz başlatılıyor: example.py
INFO:app.storage:Analiz kaydedildi: example.py
ERROR:app.analyzer:Kod analizi sırasında hata: API quota exceeded
```

---

## 🔧 Hata Yönetimi

### Yaygın Hatalar

#### 1. API Quota Exceeded (429)
**Sebep:** Gemini API limit aşımı  
**Çözüm:** 
- Yeni API key oluştur
- Limitleri beklet
- Ücretli plan'a geç

#### 2. Invalid API Key (400)
**Sebep:** Geçersiz API key  
**Çözüm:**
- API key'i kontrol et
- Environment variable'ı doğrula

#### 3. File Too Large (413)
**Sebep:** Dosya boyutu 5MB'ı aşıyor  
**Çözüm:**
- Dosyayı küçült
- Limit'i artır

#### 4. Invalid File Type (400)
**Sebep:** .py olmayan dosya  
**Çözüm:**
- Sadece Python dosyaları yükle

---

## 📈 Gelecek Geliştirmeler

### Planlanan Özellikler
1. **Çoklu dil desteği:** JavaScript, Java, C++ analizi
2. **Batch analiz:** Birden fazla dosya analizi
3. **Git entegrasyonu:** Repository analizi
4. **Webhook desteği:** Otomatik analiz tetikleme
5. **Dashboard:** Detaylı analiz raporları
6. **Export özellikleri:** PDF, HTML rapor export
7. **Kullanıcı yönetimi:** Multi-user desteği
8. **API rate limiting:** Gelişmiş limit yönetimi

### Teknik İyileştirmeler
1. **Caching:** Redis cache entegrasyonu
2. **Database:** PostgreSQL/MySQL desteği
3. **Async processing:** Celery ile arka plan işlemleri
4. **Monitoring:** Prometheus/Grafana entegrasyonu
5. **CI/CD:** GitHub Actions pipeline
6. **Documentation:** Swagger/OpenAPI geliştirme

---

## 📞 Destek

### İletişim
- **GitHub Issues:** Hata raporları ve özellik istekleri
- **Documentation:** Bu dokümantasyon
- **Examples:** `test_buggy_code.py` örnek dosyası

### Katkıda Bulunma
1. Fork yapın
2. Feature branch oluşturun
3. Değişikliklerinizi commit edin
4. Pull request gönderin

---

*Bu dokümantasyon Code Review Assistant v1.0.0 için hazırlanmıştır.* 