# Code Review Assistant - API Dokümantasyonu

## 📋 API Genel Bakış

**Base URL:** `http://localhost:8000`  
**API Version:** v1.0.0  
**Content Type:** `application/json`  
**Authentication:** API Key (Gemini API)

---

## 🔌 Endpoint'ler

### 1. Ana Sayfa

#### `GET /`
Ana sayfa - kod yükleme arayüzü

**Response:**
- **Content-Type:** `text/html`
- **Status:** `200 OK`

**Örnek:**
```bash
curl -X GET http://localhost:8000/
```

---

### 2. Kod Analizi

#### `POST /analyze`
Python dosyasını analiz eder

**Content-Type:** `multipart/form-data`

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `file` | `file` | ✅ | Python (.py) dosyası |

**Constraints:**
- Dosya boyutu: ≤ 5MB
- Dosya türü: `.py` uzantısı
- Encoding: UTF-8

**Response:**
```json
{
  "success": true,
  "result": {
    "summary": "Kod analiz özeti...",
    "suggestions": [
      "İyileştirme önerisi 1",
      "İyileştirme önerisi 2"
    ],
    "issues": [
      "Tespit edilen sorun 1",
      "Tespit edilen sorun 2"
    ],
    "security_concerns": [
      "Güvenlik endişesi 1",
      "Güvenlik endişesi 2"
    ],
    "timestamp": "2024-01-01T12:00:00"
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Hata mesajı"
}
```

**Örnek Kullanım:**
```bash
# cURL ile
curl -X POST http://localhost:8000/analyze \
  -F "file=@example.py"

# Python ile
import requests

with open('example.py', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/analyze', files=files)
    print(response.json())
```

**Hata Kodları:**
- `400 Bad Request`: Geçersiz dosya türü veya format
- `413 Payload Too Large`: Dosya boyutu limit aşımı
- `500 Internal Server Error`: Sunucu hatası

---

### 3. Analiz Geçmişi

#### `GET /history`
Son analizleri getirir

**Parameters:**
| Name | Type | Default | Description |
|------|------|---------|-------------|
| `limit` | `int` | 20 | Maksimum kayıt sayısı |

**Response:**
```json
[
  {
    "id": 1,
    "filename": "example.py",
    "created_at": "2024-01-01T12:00:00",
    "result": {
      "summary": "Kod analiz özeti...",
      "suggestions": ["öneri1"],
      "issues": ["sorun1"],
      "security_concerns": ["güvenlik1"],
      "timestamp": "2024-01-01T12:00:00"
    }
  }
]
```

**Örnek Kullanım:**
```bash
# Son 10 analizi getir
curl -X GET "http://localhost:8000/history?limit=10"

# Tüm analizleri getir
curl -X GET http://localhost:8000/history
```

---

### 4. ID'ye Göre Analiz

#### `GET /history/{analysis_id}`
Belirli bir analizi ID'ye göre getirir

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `analysis_id` | `int` | ✅ | Analiz ID'si |

**Response:**
```json
{
  "id": 1,
  "filename": "example.py",
  "code": "# Python kodu...",
  "result": {
    "summary": "Kod analiz özeti...",
    "suggestions": ["öneri1"],
    "issues": ["sorun1"],
    "security_concerns": ["güvenlik1"],
    "timestamp": "2024-01-01T12:00:00"
  },
  "created_at": "2024-01-01T12:00:00"
}
```

**Error Response:**
```json
{
  "detail": "Analiz bulunamadı"
}
```

**Örnek Kullanım:**
```bash
curl -X GET http://localhost:8000/history/1
```

**Hata Kodları:**
- `404 Not Found`: Analiz bulunamadı

---

### 5. Analiz Silme

#### `DELETE /history/{analysis_id}`
Belirli bir analizi siler

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `analysis_id` | `int` | ✅ | Silinecek analiz ID'si |

**Response:**
```json
{
  "message": "Analiz başarıyla silindi"
}
```

**Error Response:**
```json
{
  "detail": "Analiz bulunamadı"
}
```

**Örnek Kullanım:**
```bash
curl -X DELETE http://localhost:8000/history/1
```

**Hata Kodları:**
- `404 Not Found`: Analiz bulunamadı
- `500 Internal Server Error`: Silme hatası

---

### 6. İstatistikler

#### `GET /statistics`
Analiz istatistiklerini getirir

**Response:**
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

**Örnek Kullanım:**
```bash
curl -X GET http://localhost:8000/statistics
```

---

### 7. Sağlık Kontrolü

#### `GET /health`
Servis sağlık durumunu kontrol eder

**Response:**
```json
{
  "status": "healthy",
  "service": "code-review-assistant"
}
```

**Örnek Kullanım:**
```bash
curl -X GET http://localhost:8000/health
```

---

## 📊 Veri Modelleri

### AnalysisResult
```json
{
  "summary": "string",
  "suggestions": ["string"],
  "issues": ["string"],
  "security_concerns": ["string"],
  "timestamp": "datetime"
}
```

### AnalysisResponse
```json
{
  "success": "boolean",
  "result": "AnalysisResult | null",
  "error": "string | null"
}
```

### AnalysisRecord
```json
{
  "id": "integer",
  "filename": "string",
  "code": "string",
  "result": "AnalysisResult",
  "created_at": "datetime"
}
```

---

## 🔧 Kullanım Örnekleri

### Python Client Örneği

```python
import requests
import json

class CodeReviewClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def analyze_file(self, file_path):
        """Dosya analizi yapar"""
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{self.base_url}/analyze", files=files)
            return response.json()
    
    def get_history(self, limit=20):
        """Analiz geçmişini getirir"""
        response = requests.get(f"{self.base_url}/history?limit={limit}")
        return response.json()
    
    def get_analysis(self, analysis_id):
        """ID'ye göre analiz getirir"""
        response = requests.get(f"{self.base_url}/history/{analysis_id}")
        return response.json()
    
    def delete_analysis(self, analysis_id):
        """Analizi siler"""
        response = requests.delete(f"{self.base_url}/history/{analysis_id}")
        return response.json()
    
    def get_statistics(self):
        """İstatistikleri getirir"""
        response = requests.get(f"{self.base_url}/statistics")
        return response.json()

# Kullanım örneği
client = CodeReviewClient()

# Dosya analizi
result = client.analyze_file("example.py")
print(f"Analiz başarılı: {result['success']}")

# Geçmişi getir
history = client.get_history(limit=5)
print(f"Son {len(history)} analiz")

# İstatistikleri getir
stats = client.get_statistics()
print(f"Toplam analiz: {stats['total_analyses']}")
```

### JavaScript/Node.js Örneği

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

class CodeReviewClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl;
    }
    
    async analyzeFile(filePath) {
        const form = new FormData();
        form.append('file', fs.createReadStream(filePath));
        
        const response = await axios.post(`${this.baseUrl}/analyze`, form, {
            headers: form.getHeaders()
        });
        return response.data;
    }
    
    async getHistory(limit = 20) {
        const response = await axios.get(`${this.baseUrl}/history?limit=${limit}`);
        return response.data;
    }
    
    async getAnalysis(analysisId) {
        const response = await axios.get(`${this.baseUrl}/history/${analysisId}`);
        return response.data;
    }
    
    async deleteAnalysis(analysisId) {
        const response = await axios.delete(`${this.baseUrl}/history/${analysisId}`);
        return response.data;
    }
    
    async getStatistics() {
        const response = await axios.get(`${this.baseUrl}/statistics`);
        return response.data;
    }
}

// Kullanım örneği
async function main() {
    const client = new CodeReviewClient();
    
    try {
        // Dosya analizi
        const result = await client.analyzeFile('example.py');
        console.log('Analiz başarılı:', result.success);
        
        // Geçmişi getir
        const history = await client.getHistory(5);
        console.log(`Son ${history.length} analiz`);
        
        // İstatistikleri getir
        const stats = await client.getStatistics();
        console.log(`Toplam analiz: ${stats.total_analyses}`);
    } catch (error) {
        console.error('Hata:', error.message);
    }
}

main();
```

### cURL Örnekleri

```bash
#!/bin/bash

BASE_URL="http://localhost:8000"

# Dosya analizi
echo "Dosya analizi yapılıyor..."
curl -X POST "$BASE_URL/analyze" \
  -F "file=@example.py" \
  -H "Accept: application/json"

# Analiz geçmişi
echo -e "\nAnaliz geçmişi getiriliyor..."
curl -X GET "$BASE_URL/history?limit=5" \
  -H "Accept: application/json"

# İstatistikler
echo -e "\nİstatistikler getiriliyor..."
curl -X GET "$BASE_URL/statistics" \
  -H "Accept: application/json"

# Sağlık kontrolü
echo -e "\nSağlık kontrolü yapılıyor..."
curl -X GET "$BASE_URL/health" \
  -H "Accept: application/json"
```

---

## 🚨 Hata Yönetimi

### HTTP Status Kodları

| Kod | Açıklama | Örnek |
|-----|----------|-------|
| `200` | Başarılı | Analiz tamamlandı |
| `400` | Bad Request | Geçersiz dosya türü |
| `404` | Not Found | Analiz bulunamadı |
| `413` | Payload Too Large | Dosya boyutu aşımı |
| `429` | Too Many Requests | API limit aşımı |
| `500` | Internal Server Error | Sunucu hatası |

### Hata Response Formatı

```json
{
  "detail": "Hata mesajı",
  "error_code": "ERROR_CODE",
  "timestamp": "2024-01-01T12:00:00"
}
```

### Yaygın Hata Kodları

| Hata Kodu | Açıklama | Çözüm |
|-----------|----------|-------|
| `FILE_TYPE_ERROR` | Geçersiz dosya türü | Sadece .py dosyaları |
| `FILE_SIZE_ERROR` | Dosya boyutu aşımı | 5MB altında dosya |
| `API_QUOTA_EXCEEDED` | API limit aşımı | Limitleri beklet |
| `INVALID_API_KEY` | Geçersiz API key | API key'i kontrol et |
| `ANALYSIS_NOT_FOUND` | Analiz bulunamadı | Geçerli ID kullan |

---

## 🔒 Güvenlik

### API Key Güvenliği
- API key'i environment variable olarak saklayın
- Production'da HTTPS kullanın
- API key'i client tarafında expose etmeyin

### Dosya Güvenliği
- Sadece .py dosyaları kabul edilir
- Dosya boyutu 5MB ile sınırlıdır
- Dosya içeriği UTF-8 encoding ile okunur

### Rate Limiting
- Gemini API limitleri uygulanır
- Dakikalık: 60 istek
- Günlük: 15 istek

---

## 📈 Performans

### Önerilen Kullanım
- Küçük dosyalar için (< 1MB)
- Batch işlemler için araya bekleme süresi koyun
- Analiz sonuçlarını cache'leyin

### Monitoring
- `/health` endpoint'ini düzenli kontrol edin
- `/statistics` ile performans metriklerini takip edin
- Log dosyalarını izleyin

---

## 🔄 Webhook Desteği (Gelecek)

```json
{
  "webhook_url": "https://your-app.com/webhook",
  "events": ["analysis.completed", "analysis.failed"],
  "secret": "webhook_secret"
}
```

---

*Bu API dokümantasyonu Code Review Assistant v1.0.0 için hazırlanmıştır.* 