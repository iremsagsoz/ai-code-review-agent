import google.generativeai as genai
import os
from typing import Dict, List, Optional
from .models import AnalysisResult
from datetime import datetime
import logging

# Logging ayarları
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CodeAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        """CodeAnalyzer sınıfını başlatır ve Gemini API'yi yapılandırır."""
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=self.api_key)
        #self.model = genai.GenerativeModel('gemini-1.5-pro')
        self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        
    def analyze_code(self, code: str, filename: str = "unknown.py") -> AnalysisResult:
        """
        Verilen kodu analiz eder ve sonuçları döndürür.
        
        Args:
            code: Analiz edilecek kod
            filename: Dosya adı (opsiyonel)
            
        Returns:
            AnalysisResult: Analiz sonuçları
        """
        try:
            prompt = self._create_analysis_prompt(code, filename)
            response = self.model.generate_content(prompt)
            
            if not response.text:
                raise ValueError("Gemini API'den boş yanıt alındı")
            
            return self._parse_analysis_response(response.text)
            
        except Exception as e:
            logger.error(f"Kod analizi sırasında hata: {str(e)}")
            raise
    
    def _create_analysis_prompt(self, code: str, filename: str) -> str:
        """Analiz için prompt oluşturur."""
        return f"""
Aşağıdaki Python kodunu detaylı bir şekilde analiz et ve aşağıdaki formatta yanıt ver:

## ÖZET
Kodun genel amacını ve yapısını açıkla.

## ÖNERİLER
- Kod iyileştirme önerileri
- Performans optimizasyonları
- Okunabilirlik iyileştirmeleri

## SORUNLAR
- Tespit edilen hatalar
- Potansiyel buglar
- Kod kalitesi sorunları

## GÜVENLİK ENDİŞELERİ
- Güvenlik açıkları
- Veri güvenliği sorunları
- Güvenlik iyileştirme önerileri

Analiz edilecek kod ({filename}):
```python
{code}
```

Lütfen yanıtını Türkçe olarak ver ve her bölümü net bir şekilde ayır.
"""
    
    def _parse_analysis_response(self, response_text: str) -> AnalysisResult:
        """Gemini API yanıtını parse eder."""
        try:
            # Basit parsing - gerçek uygulamada daha gelişmiş parsing kullanılabilir
            sections = response_text.split('##')
            
            summary = ""
            suggestions = []
            issues = []
            security_concerns = []
            
            for section in sections:
                section = section.strip()
                if not section:
                    continue
                    
                lines = section.split('\n')
                title = lines[0].strip().upper()
                content = '\n'.join(lines[1:]).strip()
                
                if 'ÖZET' in title:
                    summary = content
                elif 'ÖNERİLER' in title:
                    suggestions = [s.strip() for s in content.split('-') if s.strip()]
                elif 'SORUNLAR' in title:
                    issues = [s.strip() for s in content.split('-') if s.strip()]
                elif 'GÜVENLİK' in title:
                    security_concerns = [s.strip() for s in content.split('-') if s.strip()]
            
            # Eğer parsing başarısız olursa, tüm metni summary olarak kullan
            if not summary:
                summary = response_text[:500] + "..." if len(response_text) > 500 else response_text
            
            return AnalysisResult(
                summary=summary,
                suggestions=suggestions,
                issues=issues,
                security_concerns=security_concerns,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Yanıt parsing hatası: {str(e)}")
            # Fallback: basit bir sonuç döndür
            return AnalysisResult(
                summary=response_text[:500] + "..." if len(response_text) > 500 else response_text,
                suggestions=[],
                issues=[],
                security_concerns=[],
                timestamp=datetime.now()
            )

def analyze_code(code: str, filename: str = "unknown.py") -> AnalysisResult:
    """
    Kod analizi için yardımcı fonksiyon.
    
    Args:
        code: Analiz edilecek kod
        filename: Dosya adı
        
    Returns:
        AnalysisResult: Analiz sonuçları
    """
    analyzer = CodeAnalyzer()
    return analyzer.analyze_code(code, filename) 