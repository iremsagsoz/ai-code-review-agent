import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Proje root'unu Python path'ine ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.analyzer import CodeAnalyzer, analyze_code
from app.models import AnalysisResult

class TestCodeAnalyzer:
    """CodeAnalyzer sınıfı için testler"""
    
    def test_init_with_api_key(self):
        """API key ile başlatma testi"""
        mock_api_key = "test_api_key"
        with patch('app.analyzer.genai') as mock_genai:
            analyzer = CodeAnalyzer(api_key=mock_api_key)
            assert analyzer.api_key == mock_api_key
            mock_genai.configure.assert_called_once_with(api_key=mock_api_key)
    
    def test_init_without_api_key(self):
        """Environment variable'dan API key alma testi"""
        mock_api_key = "env_api_key"
        with patch.dict(os.environ, {'GEMINI_API_KEY': mock_api_key}):
            with patch('app.analyzer.genai') as mock_genai:
                analyzer = CodeAnalyzer()
                assert analyzer.api_key == mock_api_key
    
    def test_init_no_api_key_error(self):
        """API key olmadan başlatma hatası testi"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="GEMINI_API_KEY environment variable is required"):
                CodeAnalyzer()
    
    def test_create_analysis_prompt(self):
        """Prompt oluşturma testi"""
        analyzer = CodeAnalyzer(api_key="test")
        code = "def hello():\n    print('Hello World')"
        filename = "test.py"
        
        prompt = analyzer._create_analysis_prompt(code, filename)
        
        assert "Python kodunu detaylı bir şekilde analiz et" in prompt
        assert "ÖZET" in prompt
        assert "ÖNERİLER" in prompt
        assert "SORUNLAR" in prompt
        assert "GÜVENLİK ENDİŞELERİ" in prompt
        assert code in prompt
        assert filename in prompt
        assert "Türkçe" in prompt
    
    def test_parse_analysis_response_success(self):
        """Başarılı yanıt parsing testi"""
        analyzer = CodeAnalyzer(api_key="test")
        response_text = """
## ÖZET
Bu kod basit bir hello world fonksiyonu içerir.

## ÖNERİLER
- Docstring eklenebilir
- Type hints kullanılabilir

## SORUNLAR
- Hata yönetimi yok

## GÜVENLİK ENDİŞELERİ
- Güvenlik riski yok
"""
        
        result = analyzer._parse_analysis_response(response_text)
        
        assert isinstance(result, AnalysisResult)
        assert "hello world fonksiyonu" in result.summary
        assert len(result.suggestions) == 2
        assert len(result.issues) == 1
        assert len(result.security_concerns) == 1
        assert isinstance(result.timestamp, datetime)
    
    def test_parse_analysis_response_fallback(self):
        """Parsing hatası durumunda fallback testi"""
        analyzer = CodeAnalyzer(api_key="test")
        response_text = "Basit bir yanıt"
        
        result = analyzer._parse_analysis_response(response_text)
        
        assert isinstance(result, AnalysisResult)
        assert result.summary == response_text
        assert result.suggestions == []
        assert result.issues == []
        assert result.security_concerns == []
    
    @patch('app.analyzer.genai')
    def test_analyze_code_success(self, mock_genai):
        """Başarılı kod analizi testi"""
        # Mock response
        mock_response = Mock()
        mock_response.text = """
## ÖZET
Test kodu analizi

## ÖNERİLER
- Test önerisi

## SORUNLAR
- Test sorunu

## GÜVENLİK ENDİŞELERİ
- Test güvenlik
"""
        mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response
        
        analyzer = CodeAnalyzer(api_key="test")
        result = analyzer.analyze_code("def test(): pass", "test.py")
        
        assert isinstance(result, AnalysisResult)
        assert "Test kodu analizi" in result.summary
    
    @patch('app.analyzer.genai')
    def test_analyze_code_empty_response(self, mock_genai):
        """Boş yanıt hatası testi"""
        mock_response = Mock()
        mock_response.text = ""
        mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response
        
        analyzer = CodeAnalyzer(api_key="test")
        
        with pytest.raises(ValueError, match="Gemini API'den boş yanıt alındı"):
            analyzer.analyze_code("def test(): pass", "test.py")
    
    @patch('app.analyzer.genai')
    def test_analyze_code_api_error(self, mock_genai):
        """API hatası testi"""
        mock_genai.GenerativeModel.return_value.generate_content.side_effect = Exception("API Error")
        
        analyzer = CodeAnalyzer(api_key="test")
        
        with pytest.raises(Exception, match="API Error"):
            analyzer.analyze_code("def test(): pass", "test.py")

class TestAnalyzeCodeFunction:
    """analyze_code yardımcı fonksiyonu için testler"""
    
    @patch('app.analyzer.CodeAnalyzer')
    def test_analyze_code_function(self, mock_analyzer_class):
        """analyze_code fonksiyonu testi"""
        mock_analyzer = Mock()
        mock_result = AnalysisResult(
            summary="Test",
            suggestions=[],
            issues=[],
            security_concerns=[],
            timestamp=datetime.now()
        )
        mock_analyzer.analyze_code.return_value = mock_result
        mock_analyzer_class.return_value = mock_analyzer
        
        result = analyze_code("def test(): pass", "test.py")
        
        assert result == mock_result
        mock_analyzer.analyze_code.assert_called_once_with("def test(): pass", "test.py")

class TestAnalysisResultModel:
    """AnalysisResult model testleri"""
    
    def test_analysis_result_creation(self):
        """AnalysisResult oluşturma testi"""
        timestamp = datetime.now()
        result = AnalysisResult(
            summary="Test summary",
            suggestions=["Suggestion 1", "Suggestion 2"],
            issues=["Issue 1"],
            security_concerns=["Security 1"],
            timestamp=timestamp
        )
        
        assert result.summary == "Test summary"
        assert len(result.suggestions) == 2
        assert len(result.issues) == 1
        assert len(result.security_concerns) == 1
        assert result.timestamp == timestamp
    
    def test_analysis_result_empty_lists(self):
        """Boş listelerle AnalysisResult oluşturma testi"""
        timestamp = datetime.now()
        result = AnalysisResult(
            summary="Test",
            suggestions=[],
            issues=[],
            security_concerns=[],
            timestamp=timestamp
        )
        
        assert result.suggestions == []
        assert result.issues == []
        assert result.security_concerns == []

class TestIntegration:
    """Entegrasyon testleri"""
    
    @patch('app.analyzer.genai')
    def test_full_analysis_workflow(self, mock_genai):
        """Tam analiz workflow testi"""
        # Mock setup
        mock_response = Mock()
        mock_response.text = """
## ÖZET
Bu kod bir hesap makinesi uygulamasıdır.

## ÖNERİLER
- Input validation eklenebilir
- Error handling iyileştirilebilir

## SORUNLAR
- Division by zero kontrolü yok

## GÜVENLİK ENDİŞELERİ
- User input sanitization gerekli
"""
        mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response
        
        # Test kodu
        test_code = """
def calculator():
    a = input("İlk sayı: ")
    b = input("İkinci sayı: ")
    return int(a) / int(b)
"""
        
        result = analyze_code(test_code, "calculator.py")
        
        # Assertions
        assert isinstance(result, AnalysisResult)
        assert "hesap makinesi" in result.summary.lower()
        assert len(result.suggestions) >= 1
        assert len(result.issues) >= 1
        assert len(result.security_concerns) >= 1
        assert isinstance(result.timestamp, datetime)

if __name__ == "__main__":
    pytest.main([__file__]) 