import json
import os
from typing import List, Optional, Dict, Any
from datetime import datetime
from .models import AnalysisResult
import logging

logger = logging.getLogger(__name__)

class AnalysisStorage:
    def __init__(self, storage_file: str = "analysis_history.json"):
        """
        AnalysisStorage sınıfını başlatır.
        
        Args:
            storage_file: Analiz geçmişinin saklanacağı JSON dosyası
        """
        self.storage_file = storage_file
        self._ensure_storage_file_exists()
    
    def _ensure_storage_file_exists(self):
        """Storage dosyasının var olduğundan emin olur."""
        if not os.path.exists(self.storage_file):
            self._save_analyses([])
    
    def save_analysis(self, filename: str, code: str, result: AnalysisResult) -> bool:
        """
        Bir analiz sonucunu kaydeder.
        
        Args:
            filename: Analiz edilen dosya adı
            code: Analiz edilen kod
            result: Analiz sonucu
            
        Returns:
            bool: Kaydetme başarılı mı?
        """
        try:
            analyses = self._load_analyses()
            
            analysis_record = {
                "id": len(analyses) + 1,
                "filename": filename,
                "code": code,
                "result": {
                    "summary": result.summary,
                    "suggestions": result.suggestions,
                    "issues": result.issues,
                    "security_concerns": result.security_concerns,
                    "timestamp": result.timestamp.isoformat()
                },
                "created_at": datetime.now().isoformat()
            }
            
            analyses.append(analysis_record)
            self._save_analyses(analyses)
            
            logger.info(f"Analiz kaydedildi: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Analiz kaydetme hatası: {str(e)}")
            return False
    
    def get_analysis_by_id(self, analysis_id: int) -> Optional[Dict[str, Any]]:
        """
        ID'ye göre analiz kaydını getirir.
        
        Args:
            analysis_id: Analiz ID'si
            
        Returns:
            Optional[Dict]: Analiz kaydı veya None
        """
        try:
            analyses = self._load_analyses()
            for analysis in analyses:
                if analysis["id"] == analysis_id:
                    return analysis
            return None
            
        except Exception as e:
            logger.error(f"Analiz getirme hatası: {str(e)}")
            return None
    
    def get_recent_analyses(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Son analizleri getirir.
        
        Args:
            limit: Getirilecek maksimum analiz sayısı
            
        Returns:
            List[Dict]: Son analizler listesi
        """
        try:
            analyses = self._load_analyses()
            return analyses[-limit:] if len(analyses) > limit else analyses
            
        except Exception as e:
            logger.error(f"Son analizler getirme hatası: {str(e)}")
            return []
    
    def delete_analysis(self, analysis_id: int) -> bool:
        """
        Bir analiz kaydını siler.
        
        Args:
            analysis_id: Silinecek analiz ID'si
            
        Returns:
            bool: Silme başarılı mı?
        """
        try:
            analyses = self._load_analyses()
            analyses = [a for a in analyses if a["id"] != analysis_id]
            self._save_analyses(analyses)
            
            logger.info(f"Analiz silindi: {analysis_id}")
            return True
            
        except Exception as e:
            logger.error(f"Analiz silme hatası: {str(e)}")
            return False
    
    def clear_all_analyses(self) -> bool:
        """
        Tüm analiz geçmişini temizler.
        
        Returns:
            bool: Temizleme başarılı mı?
        """
        try:
            self._save_analyses([])
            logger.info("Tüm analiz geçmişi temizlendi")
            return True
            
        except Exception as e:
            logger.error(f"Analiz geçmişi temizleme hatası: {str(e)}")
            return False
    
    def _load_analyses(self) -> List[Dict[str, Any]]:
        """Analiz geçmişini dosyadan yükler."""
        try:
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_analyses(self, analyses: List[Dict[str, Any]]):
        """Analiz geçmişini dosyaya kaydeder."""
        with open(self.storage_file, 'w', encoding='utf-8') as f:
            json.dump(analyses, f, ensure_ascii=False, indent=2)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Analiz istatistiklerini getirir.
        
        Returns:
            Dict: İstatistikler
        """
        try:
            analyses = self._load_analyses()
            
            total_analyses = len(analyses)
            total_issues = sum(len(a["result"]["issues"]) for a in analyses)
            total_suggestions = sum(len(a["result"]["suggestions"]) for a in analyses)
            total_security_concerns = sum(len(a["result"]["security_concerns"]) for a in analyses)
            
            return {
                "total_analyses": total_analyses,
                "total_issues": total_issues,
                "total_suggestions": total_suggestions,
                "total_security_concerns": total_security_concerns,
                "average_issues_per_analysis": total_issues / total_analyses if total_analyses > 0 else 0,
                "average_suggestions_per_analysis": total_suggestions / total_analyses if total_analyses > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"İstatistik hesaplama hatası: {str(e)}")
            return {} 