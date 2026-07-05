# Code Review Assistant - Geliştirici Rehberi

## 📋 İçindekiler

1. [Proje Kurulumu](#proje-kurulumu)
2. [Geliştirme Ortamı](#geliştirme-ortamı)
3. [Kod Standartları](#kod-standartları)
4. [Test Yazma](#test-yazma)
5. [Yeni Özellik Geliştirme](#yeni-özellik-geliştirme)
6. [Hata Ayıklama](#hata-ayıklama)
7. [Deployment](#deployment)
8. [Katkıda Bulunma](#katkıda-bulunma)

---

## 🚀 Proje Kurulumu

### Gereksinimler
- Python 3.11+
- pip
- git
- Docker (opsiyonel)

### Adım Adım Kurulum

```bash
# 1. Repository'yi klonlayın
git clone https://github.com/your-username/code-review-assistant.git
cd code-review-assistant

# 2. Sanal ortam oluşturun
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows

# 3. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 4. Environment variables ayarlayın
cp env.example .env
# .env dosyasını düzenleyin ve API key'inizi ekleyin

# 5. Uygulamayı başlatın
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker ile Kurulum

```bash
# Image oluşturun
docker build -t code-review-assistant .

# Container çalıştırın
docker run -p 8000:8000 -e GEMINI_API_KEY="your-key" code-review-assistant
```

---

## 🔧 Geliştirme Ortamı

### IDE Önerileri
- **VS Code** (önerilen)
  - Python extension
  - FastAPI extension
  - Docker extension
- **PyCharm**
- **Vim/Emacs** (terminal tabanlı)

### VS Code Ayarları

`.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "python.testing.pytestEnabled": true,
    "python.testing.pytestArgs": ["tests/"]
}
```

### Geliştirme Araçları

```bash
# Kod formatlama
pip install black isort

# Linting
pip install pylint flake8

# Type checking
pip install mypy

# Test coverage
pip install pytest-cov
```

---

## 📝 Kod Standartları

### Python Kod Standartları

#### 1. PEP 8 Uyumluluğu
```python
# ✅ Doğru
def analyze_code(code: str, filename: str = "unknown.py") -> AnalysisResult:
    """Kod analizi yapar."""
    pass

# ❌ Yanlış
def analyzeCode(code,filename="unknown.py"):
    pass
```

#### 2. Type Hints Kullanımı
```python
from typing import List, Optional, Dict, Any

def get_analysis_by_id(analysis_id: int) -> Optional[Dict[str, Any]]:
    """ID'ye göre analiz getirir."""
    pass
```

#### 3. Docstring Formatı
```python
def save_analysis(self, filename: str, code: str, result: AnalysisResult) -> bool:
    """
    Bir analiz sonucunu kaydeder.
    
    Args:
        filename: Analiz edilen dosya adı
        code: Analiz edilen kod
        result: Analiz sonucu
        
    Returns:
        bool: Kaydetme başarılı mı?
        
    Raises:
        ValueError: Geçersiz parametreler
        IOError: Dosya yazma hatası
    """
    pass
```

#### 4. Import Sıralaması
```python
# 1. Standard library imports
import json
import os
from typing import List, Optional

# 2. Third-party imports
import google.generativeai as genai
from fastapi import FastAPI, HTTPException

# 3. Local imports
from .models import AnalysisResult
from .storage import AnalysisStorage
```

### FastAPI Standartları

#### 1. Endpoint Tanımları
```python
@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_file(file: UploadFile = File(...)) -> AnalysisResponse:
    """Yüklenen Python dosyasını analiz eder."""
    pass
```

#### 2. Error Handling
```python
@app.get("/history/{analysis_id}")
async def get_analysis_by_id(analysis_id: int):
    """ID'ye göre analiz kaydını getirir."""
    try:
        analysis = storage.get_analysis_by_id(analysis_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analiz bulunamadı")
        return analysis
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analiz getirme hatası: {str(e)}")
        raise HTTPException(status_code=500, detail="Sunucu hatası")
```

#### 3. Response Models
```python
class AnalysisResponse(BaseModel):
    success: bool
    result: Optional[AnalysisResult] = None
    error: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
```

---

## 🧪 Test Yazma

### Test Yapısı

```
tests/
├── __init__.py
├── conftest.py              # Test konfigürasyonu
├── test_analyzer.py         # Analyzer testleri
├── test_main.py            # Main endpoint testleri
├── test_storage.py         # Storage testleri
└── fixtures/               # Test verileri
    ├── sample_code.py
    └── mock_responses.json
```

### Test Yazma Örnekleri

#### 1. Unit Test
```python
import pytest
from app.analyzer import CodeAnalyzer
from app.models import AnalysisResult

class TestCodeAnalyzer:
    def test_analyzer_initialization(self):
        """Analyzer başlatma testi."""
        analyzer = CodeAnalyzer(api_key="test_key")
        assert analyzer.api_key == "test_key"
        assert analyzer.model is not None
    
    def test_analyze_code_success(self, mock_gemini_response):
        """Başarılı kod analizi testi."""
        analyzer = CodeAnalyzer(api_key="test_key")
        result = analyzer.analyze_code("print('Hello World')")
        
        assert isinstance(result, AnalysisResult)
        assert result.summary is not None
        assert isinstance(result.suggestions, list)
    
    def test_analyze_code_empty(self):
        """Boş kod analizi testi."""
        analyzer = CodeAnalyzer(api_key="test_key")
        
        with pytest.raises(ValueError):
            analyzer.analyze_code("")
```

#### 2. Integration Test
```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_analyze_endpoint_success():
    """Analiz endpoint başarı testi."""
    with open("tests/fixtures/sample_code.py", "rb") as f:
        response = client.post("/analyze", files={"file": f})
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "result" in data

def test_analyze_endpoint_invalid_file():
    """Geçersiz dosya testi."""
    with open("tests/fixtures/invalid.txt", "rb") as f:
        response = client.post("/analyze", files={"file": f})
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is False
    assert "error" in data
```

#### 3. Fixture Kullanımı
```python
# conftest.py
import pytest
from unittest.mock import Mock

@pytest.fixture
def mock_gemini_response():
    """Mock Gemini API yanıtı."""
    mock_response = Mock()
    mock_response.text = """
    ## ÖZET
    Bu kod basit bir hello world uygulamasıdır.
    
    ## ÖNERİLER
    - Daha açıklayıcı değişken isimleri kullanın
    
    ## SORUNLAR
    - Hata yönetimi eksik
    
    ## GÜVENLİK ENDİŞELERİ
    - Güvenlik sorunu yok
    """
    return mock_response

@pytest.fixture
def sample_analysis_result():
    """Örnek analiz sonucu."""
    return AnalysisResult(
        summary="Test özeti",
        suggestions=["Test önerisi"],
        issues=["Test sorunu"],
        security_concerns=["Test güvenlik"],
        timestamp=datetime.now()
    )
```

### Test Çalıştırma

```bash
# Tüm testler
pytest

# Belirli test dosyası
pytest tests/test_analyzer.py

# Verbose mod
pytest -v

# Coverage ile
pytest --cov=app --cov-report=html

# Belirli test
pytest tests/test_analyzer.py::TestCodeAnalyzer::test_analyzer_initialization
```

---

## 🚀 Yeni Özellik Geliştirme

### 1. Feature Branch Oluşturma

```bash
# Ana branch'i güncelleyin
git checkout main
git pull origin main

# Feature branch oluşturun
git checkout -b feature/new-feature-name

# Geliştirmeye başlayın
# ... kod yazın ...

# Commit'leyin
git add .
git commit -m "feat: yeni özellik eklendi"

# Push edin
git push origin feature/new-feature-name
```

### 2. Yeni Endpoint Ekleme

```python
# app/main.py
@app.get("/api/v1/analyses/{analysis_id}/export")
async def export_analysis(analysis_id: int, format: str = "json"):
    """
    Analizi belirtilen formatta export eder.
    
    Args:
        analysis_id: Analiz ID'si
        format: Export formatı (json, pdf, html)
    """
    try:
        analysis = storage.get_analysis_by_id(analysis_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analiz bulunamadı")
        
        if format == "json":
            return analysis
        elif format == "pdf":
            return export_to_pdf(analysis)
        elif format == "html":
            return export_to_html(analysis)
        else:
            raise HTTPException(status_code=400, detail="Geçersiz format")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export hatası: {str(e)}")
        raise HTTPException(status_code=500, detail="Export hatası")
```

### 3. Yeni Model Ekleme

```python
# app/models.py
class ExportRequest(BaseModel):
    format: str = Field(..., regex="^(json|pdf|html)$")
    include_code: bool = True
    include_timestamp: bool = True

class ExportResponse(BaseModel):
    content: str
    format: str
    filename: str
    size: int
```

### 4. Yeni Servis Ekleme

```python
# app/services/export_service.py
from typing import Dict, Any
from ..models import AnalysisResult, ExportRequest, ExportResponse

class ExportService:
    def __init__(self):
        self.supported_formats = ["json", "pdf", "html"]
    
    def export_analysis(self, analysis: Dict[str, Any], request: ExportRequest) -> ExportResponse:
        """Analizi export eder."""
        if request.format == "json":
            return self._export_to_json(analysis, request)
        elif request.format == "pdf":
            return self._export_to_pdf(analysis, request)
        elif request.format == "html":
            return self._export_to_html(analysis, request)
        else:
            raise ValueError(f"Desteklenmeyen format: {request.format}")
    
    def _export_to_json(self, analysis: Dict[str, Any], request: ExportRequest) -> ExportResponse:
        """JSON formatında export."""
        content = json.dumps(analysis, ensure_ascii=False, indent=2)
        return ExportResponse(
            content=content,
            format="json",
            filename=f"analysis_{analysis['id']}.json",
            size=len(content.encode('utf-8'))
        )
```

---

## 🐛 Hata Ayıklama

### 1. Logging Kullanımı

```python
import logging

# Logger oluşturma
logger = logging.getLogger(__name__)

# Farklı log seviyeleri
logger.debug("Debug mesajı")
logger.info("Bilgi mesajı")
logger.warning("Uyarı mesajı")
logger.error("Hata mesajı")
logger.critical("Kritik hata mesajı")

# Exception logging
try:
    # riskli kod
    pass
except Exception as e:
    logger.error(f"Hata oluştu: {str(e)}", exc_info=True)
```

### 2. Debug Modu

```python
# main.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="debug"
    )
```

### 3. Environment Variables

```python
# .env
DEBUG=true
LOG_LEVEL=DEBUG
GEMINI_API_KEY=your_api_key
```

### 4. VS Code Debugging

`.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "FastAPI Debug",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": [
                "app.main:app",
                "--reload",
                "--host",
                "0.0.0.0",
                "--port",
                "8000"
            ],
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        }
    ]
}
```

---

## 🚀 Deployment

### 1. Production Konfigürasyonu

```python
# config.py
import os
from typing import Optional

class Settings:
    # API Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY")
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # Storage Configuration
    STORAGE_FILE: str = os.getenv("STORAGE_FILE", "analysis_history.json")
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Security Configuration
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "*").split(",")

settings = Settings()
```

### 2. Gunicorn ile Production

```bash
# requirements.txt'ye ekleyin
gunicorn==21.2.0

# Gunicorn konfigürasyonu
gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --timeout 120 \
    --keep-alive 2 \
    --max-requests 1000 \
    --max-requests-jitter 100
```

### 3. Docker Production

```dockerfile
# Dockerfile.prod
FROM python:3.11-slim

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

EXPOSE 8000

CMD ["gunicorn", "app.main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### 4. Environment Variables

```bash
# .env.prod
GEMINI_API_KEY=your_production_api_key
HOST=0.0.0.0
PORT=8000
STORAGE_FILE=/data/analysis_history.json
LOG_LEVEL=WARNING
DEBUG=false
CORS_ORIGINS=https://yourdomain.com,https://api.yourdomain.com
```

---

## 🤝 Katkıda Bulunma

### 1. Pull Request Süreci

1. **Issue oluşturun** (eğer yoksa)
2. **Feature branch oluşturun**
3. **Kodunuzu yazın**
4. **Testlerinizi ekleyin**
5. **Dokümantasyonu güncelleyin**
6. **Pull request oluşturun**

### 2. Commit Mesaj Standartları

```
feat: yeni özellik eklendi
fix: hata düzeltildi
docs: dokümantasyon güncellendi
style: kod formatı düzeltildi
refactor: kod yeniden düzenlendi
test: test eklendi
chore: bakım işlemi
```

### 3. Code Review Checklist

- [ ] Kod standartlarına uygun
- [ ] Type hints eklenmiş
- [ ] Docstring'ler yazılmış
- [ ] Testler eklenmiş
- [ ] Testler geçiyor
- [ ] Dokümantasyon güncellenmiş
- [ ] Güvenlik kontrolü yapılmış

### 4. Issue Template

```markdown
## Açıklama
[Özelliğin/hatanın açıklaması]

## Beklenen Davranış
[Ne olması gerekiyor]

## Mevcut Davranış
[Şu anda ne oluyor]

## Adımlar
1. [Adım 1]
2. [Adım 2]
3. [Adım 3]

## Ortam
- OS: [Windows/Mac/Linux]
- Python Version: [3.11+]
- Browser: [Chrome/Firefox/Safari]

## Ek Bilgiler
[Ekran görüntüleri, loglar, vb.]
```

---

## 📚 Faydalı Kaynaklar

### Dokümantasyon
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [Google Gemini API](https://ai.google.dev/gemini-api/docs)
- [Pytest Documentation](https://docs.pytest.org/)

### Araçlar
- [Black Code Formatter](https://black.readthedocs.io/)
- [Pylint](https://pylint.pycqa.org/)
- [MyPy](https://mypy.readthedocs.io/)
- [Pre-commit Hooks](https://pre-commit.com/)

### Best Practices
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [FastAPI Best Practices](https://fastapi.tiangolo.com/tutorial/best-practices/)
- [Testing Best Practices](https://realpython.com/python-testing/)

---

## 📞 İletişim

- **GitHub Issues:** [Repository Issues](https://github.com/your-username/code-review-assistant/issues)
- **Discussions:** [GitHub Discussions](https://github.com/your-username/code-review-assistant/discussions)
- **Email:** your-email@example.com

---

*Bu geliştirici rehberi Code Review Assistant v1.0.0 için hazırlanmıştır.* 