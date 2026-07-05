import pytest
import tempfile
import os
import sys
from unittest.mock import patch, MagicMock
from datetime import datetime

# Add the parent directory to the path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.models import AnalysisResult, AnalysisResponse

# Create test client
from fastapi.testclient import TestClient
client = TestClient(app)

class TestMainEndpoints:
    """FastAPI endpoint'leri için testler"""
    
    def test_index_endpoint(self):
        """Ana sayfa endpoint testi"""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "Kod Analiz Asistanı" in response.text
    
    @patch('app.main.analyze_code')
    def test_analyze_endpoint_success(self, mock_analyze_code):
        """Başarılı analiz endpoint testi"""
        # Mock analiz sonucu
        mock_result = AnalysisResult(
            summary="Test summary",
            suggestions=["Suggestion 1"],
            issues=["Issue 1"],
            security_concerns=["Security 1"],
            timestamp=datetime.now()
        )
        mock_analyze_code.return_value = mock_result
        
        # Test dosyası oluştur
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write("def test(): pass")
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test.py", f, "text/plain")}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["result"]["summary"] == "Test summary"
            assert len(data["result"]["suggestions"]) == 1
            assert len(data["result"]["issues"]) == 1
            assert len(data["result"]["security_concerns"]) == 1
            
        finally:
            os.unlink(test_file_path)
    
    def test_analyze_endpoint_wrong_file_type(self):
        """Yanlış dosya türü testi"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("This is not Python code")
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test.txt", f, "text/plain")}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "Python (.py) dosyaları" in data["error"]
            
        finally:
            os.unlink(test_file_path)
    
    def test_analyze_endpoint_empty_file(self):
        """Boş dosya testi"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write("")
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test.py", f, "text/plain")}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "boş olamaz" in data["error"]
            
        finally:
            os.unlink(test_file_path)
    
    def test_analyze_endpoint_large_file(self):
        """Büyük dosya testi"""
        # 6MB'lık dosya oluştur
        large_content = "def test():\n    pass\n" * 200000  # ~6MB
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(large_content)
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test.py", f, "text/plain")}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "çok büyük" in data["error"]
            
        finally:
            os.unlink(test_file_path)
    
    @patch('app.main.analyze_code')
    def test_analyze_endpoint_analysis_error(self, mock_analyze_code):
        """Analiz hatası testi"""
        mock_analyze_code.side_effect = Exception("API Error")
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write("def test(): pass")
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test.py", f, "text/plain")}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "API Error" in data["error"]
            
        finally:
            os.unlink(test_file_path)
    
    @patch('app.main.storage')
    def test_history_endpoint(self, mock_storage):
        """Geçmiş endpoint testi"""
        mock_analyses = [
            {
                "id": "test-id-1",
                "filename": "test1.py",
                "timestamp": datetime.now().isoformat(),
                "summary": "Test summary 1"
            },
            {
                "id": "test-id-2", 
                "filename": "test2.py",
                "timestamp": datetime.now().isoformat(),
                "summary": "Test summary 2"
            }
        ]
        mock_storage.get_recent_analyses.return_value = mock_analyses
        
        response = client.get("/history")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["filename"] == "test1.py"
        assert data[1]["filename"] == "test2.py"
    
    @patch('app.main.storage')
    def test_history_endpoint_error(self, mock_storage):
        """Geçmiş endpoint hata testi"""
        mock_storage.get_recent_analyses.side_effect = Exception("Storage error")
        
        response = client.get("/history")
        assert response.status_code == 500
    
    @patch('app.main.storage')
    def test_get_analysis_by_id_success(self, mock_storage):
        """ID ile analiz getirme başarı testi"""
        mock_analysis = {
            "id": "test-id",
            "filename": "test.py",
            "timestamp": datetime.now().isoformat(),
            "summary": "Test summary",
            "suggestions": ["Suggestion 1"],
            "issues": ["Issue 1"],
            "security_concerns": ["Security 1"]
        }
        mock_storage.get_analysis_by_id.return_value = mock_analysis
        
        response = client.get("/history/test-id")
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "test.py"
        assert data["summary"] == "Test summary"
    
    @patch('app.main.storage')
    def test_get_analysis_by_id_not_found(self, mock_storage):
        """ID ile analiz getirme bulunamadı testi"""
        mock_storage.get_analysis_by_id.return_value = None
        
        response = client.get("/history/nonexistent-id")
        assert response.status_code == 404
    
    @patch('app.main.storage')
    def test_delete_analysis_success(self, mock_storage):
        """Analiz silme başarı testi"""
        mock_storage.delete_analysis.return_value = True
        
        response = client.delete("/history/test-id")
        assert response.status_code == 200
        assert response.json()["message"] == "Analiz başarıyla silindi"
    
    @patch('app.main.storage')
    def test_delete_analysis_not_found(self, mock_storage):
        """Analiz silme bulunamadı testi"""
        mock_storage.delete_analysis.return_value = False
        
        response = client.delete("/history/nonexistent-id")
        assert response.status_code == 404
    
    @patch('app.main.storage')
    def test_statistics_endpoint(self, mock_storage):
        """İstatistik endpoint testi"""
        mock_stats = {
            "total_analyses": 10,
            "recent_analyses": 5,
            "average_suggestions": 3.2,
            "common_issues": ["Syntax Error", "Security Issue"]
        }
        mock_storage.get_statistics.return_value = mock_stats
        
        response = client.get("/statistics")
        assert response.status_code == 200
        data = response.json()
        assert data["total_analyses"] == 10
        assert data["recent_analyses"] == 5
        assert data["average_suggestions"] == 3.2
    
    def test_health_check_endpoint(self):
        """Sağlık kontrolü endpoint testi"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data

class TestFileUploadValidation:
    """Dosya yükleme doğrulama testleri"""
    
    def test_no_file_uploaded(self):
        """Dosya yüklenmedi testi"""
        response = client.post("/analyze")
        assert response.status_code == 422  # Validation error
    
    def test_file_without_extension(self):
        """Uzantısız dosya testi"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("def test(): pass")
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test", f, "text/plain")}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "Python (.py) dosyaları" in data["error"]
            
        finally:
            os.unlink(test_file_path)
    
    def test_file_with_wrong_extension(self):
        """Yanlış uzantılı dosya testi"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
            f.write("function test() {}")
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test.js", f, "text/plain")}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "Python (.py) dosyaları" in data["error"]
            
        finally:
            os.unlink(test_file_path)

class TestErrorHandling:
    """Hata yönetimi testleri"""
    
    @patch('app.main.storage')
    def test_storage_error_handling(self, mock_storage):
        """Depolama hatası yönetimi testi"""
        mock_storage.save_analysis.side_effect = Exception("Storage error")
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write("def test(): pass")
            test_file_path = f.name
        
        try:
            with open(test_file_path, 'rb') as f:
                response = client.post(
                    "/analyze",
                    files={"file": ("test.py", f, "text/plain")}
                )
            
            assert response.status_code == 500
            
        finally:
            os.unlink(test_file_path)
    
    @patch('app.main.storage')
    def test_storage_get_by_id_error(self, mock_storage):
        """Depolama ID getirme hatası testi"""
        mock_storage.get_analysis_by_id.side_effect = Exception("Storage error")
        
        response = client.get("/history/test-id")
        assert response.status_code == 500 