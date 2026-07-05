from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import os
import logging
from typing import Optional
import uvicorn
from app.agent import CodeReviewAgent
from dotenv import load_dotenv
from pathlib import Path
# .env dosyasını yükle
load_dotenv()

from .analyzer import analyze_code
from .storage import AnalysisStorage
from .models import AnalysisResponse

# Logging ayarları
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI uygulaması
app = FastAPI(
    title="Kod Analiz Asistanı",
    description="Python kodlarını AI destekli analiz eden web uygulaması",
    version="1.0.0"
)

# Templates ve static dosyalar
templates = Jinja2Templates(directory="app/templates")

# Storage instance
storage = AnalysisStorage()

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Ana sayfa - kod yükleme arayüzü"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...)) -> AnalysisResponse:
    """
    Yüklenen Python dosyasını analiz eder.
    
    Args:
        file: Yüklenecek Python dosyası
        
    Returns:
        AnalysisResponse: Analiz sonucu
    """
    try:
        # Dosya türü kontrolü
        if not file.filename.endswith('.py'):
            return AnalysisResponse(
                success=False,
                error="Sadece Python (.py) dosyaları kabul edilir."
            )
        
        # Dosya boyutu kontrolü (5MB limit)
        file_size = 0
        content = ""
        
        # Dosya içeriğini oku
        while chunk := await file.read(8192):
            file_size += len(chunk)
            if file_size > 5 * 1024 * 1024:  # 5MB
                return AnalysisResponse(
                    success=False,
                    error="Dosya boyutu 5MB'dan büyük olamaz."
                )
            content += chunk.decode('utf-8')
        
        if not content.strip():
            return AnalysisResponse(
                success=False,
                error="Dosya boş olamaz."
            )
        
        # Kod analizi
        logger.info(f"Analiz başlatılıyor: {file.filename}")
        result = analyze_code(content, file.filename)
        
        # Sonucu kaydet
        storage.save_analysis(file.filename, content, result)
        
        logger.info(f"Analiz tamamlandı: {file.filename}")
        
        return AnalysisResponse(
            success=True,
            result=result
        )
        
    except Exception as e:
        logger.error(f"Analiz hatası: {str(e)}")
        return AnalysisResponse(
            success=False,
            error=f"Analiz sırasında hata oluştu: {str(e)}"
        )

@app.get("/history")
async def get_history():
    """Analiz geçmişini getirir."""
    try:
        history = storage.get_recent_analyses(limit=20)
        return history
    except Exception as e:
        logger.error(f"Geçmiş getirme hatası: {str(e)}")
        return []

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

@app.delete("/history/{analysis_id}")
async def delete_analysis(analysis_id: int):
    """Analiz kaydını siler."""
    try:
        success = storage.delete_analysis(analysis_id)
        if not success:
            raise HTTPException(status_code=404, detail="Analiz bulunamadı")
        return {"message": "Analiz başarıyla silindi"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analiz silme hatası: {str(e)}")
        raise HTTPException(status_code=500, detail="Sunucu hatası")

@app.get("/statistics")
async def get_statistics():
    """Analiz istatistiklerini getirir."""
    try:
        stats = storage.get_statistics()
        return stats
    except Exception as e:
        logger.error(f"İstatistik getirme hatası: {str(e)}")
        return {}

@app.get("/health")
async def health_check():
    """Sağlık kontrolü endpoint'i."""
    return {"status": "healthy", "service": "code-review-assistant"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    ) 

@app.get("/agent/scan")
async def scan_project(project_path: str):
    agent = CodeReviewAgent(project_path)
    result = agent.scan_project()
    return result

@app.get("/agent/analyze")
async def analyze_project(project_path: str):
    agent = CodeReviewAgent(project_path)
    result = agent.analyze_project()
    return result

@app.get("/agent/report")
async def agent_report(project_path: str, request: Request):
    agent = CodeReviewAgent(project_path)
    result = agent.analyze_project()
    return templates.TemplateResponse(
        "agent_report.html",
        {
            "request": request,
            "result": result
        }
    )

@app.get("/agent/report/current")
async def agent_current_report(request: Request):
    project_path = str(Path.cwd())
    agent = CodeReviewAgent(project_path)
    result = agent.analyze_project()

    return templates.TemplateResponse(
        "agent_report.html",
        {
            "request": request,
            "result": result
        }
    )