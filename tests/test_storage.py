import pytest
import os
import json
import tempfile
from unittest.mock import patch, mock_open
from datetime import datetime

from app.storage import AnalysisStorage
from app.models import AnalysisResult

class TestAnalysisStorage:
    """AnalysisStorage sınıfı için testler"""
    
    def setup_method(self):
        """Her test öncesi çalışır"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_storage_file = os.path.join(self.temp_dir, "test_history.json")
        self.storage = AnalysisStorage(self.test_storage_file)
    
    def teardown_method(self):
        """Her test sonrası çalışır"""
        # Test dosyalarını temizle
        if os.path.exists(self.test_storage_file):
            os.remove(self.test_storage_file)
        if os.path.exists(self.temp_dir):
            os.rmdir(self.temp_dir)
    
    def test_init_creates_storage_file(self):
        """Storage dosyası oluşturma testi"""
        assert os.path.exists(self.test_storage_file)
        
        with open(self.test_storage_file, 'r') as f:
            content = json.load(f)
            assert content == []
    
    def test_save_analysis_success(self):
        """Başarılı analiz kaydetme testi"""
        result = AnalysisResult(
            summary="Test summary",
            suggestions=["Suggestion 1"],
            issues=["Issue 1"],
            security_concerns=["Security 1"],
            timestamp=datetime.now()
        )
        
        success = self.storage.save_analysis("test.py", "def test(): pass", result)
        
        assert success is True
        
        # Dosyada kaydedildiğini kontrol et
        with open(self.test_storage_file, 'r') as f:
            analyses = json.load(f)
            assert len(analyses) == 1
            assert analyses[0]["filename"] == "test.py"
            assert analyses[0]["code"] == "def test(): pass"
            assert analyses[0]["result"]["summary"] == "Test summary"
    
    def test_save_analysis_multiple(self):
        """Çoklu analiz kaydetme testi"""
        result1 = AnalysisResult(
            summary="Test 1",
            suggestions=[],
            issues=[],
            security_concerns=[],
            timestamp=datetime.now()
        )
        
        result2 = AnalysisResult(
            summary="Test 2",
            suggestions=[],
            issues=[],
            security_concerns=[],
            timestamp=datetime.now()
        )
        
        self.storage.save_analysis("test1.py", "code1", result1)
        self.storage.save_analysis("test2.py", "code2", result2)
        
        with open(self.test_storage_file, 'r') as f:
            analyses = json.load(f)
            assert len(analyses) == 2
            assert analyses[0]["id"] == 1
            assert analyses[1]["id"] == 2
    
    def test_save_analysis_error(self):
        """Analiz kaydetme hatası testi"""
        # Geçersiz dosya yolu ile storage oluştur
        invalid_storage = AnalysisStorage("/invalid/path/test.json")
        
        result = AnalysisResult(
            summary="Test",
            suggestions=[],
            issues=[],
            security_concerns=[],
            timestamp=datetime.now()
        )
        
        success = invalid_storage.save_analysis("test.py", "code", result)
        assert success is False
    
    def test_get_analysis_by_id_success(self):
        """ID ile analiz getirme başarı testi"""
        result = AnalysisResult(
            summary="Test",
            suggestions=[],
            issues=[],
            security_concerns=[],
            timestamp=datetime.now()
        )
        
        self.storage.save_analysis("test.py", "code", result)
        
        analysis = self.storage.get_analysis_by_id(1)
        assert analysis is not None
        assert analysis["filename"] == "test.py"
        assert analysis["id"] == 1
    
    def test_get_analysis_by_id_not_found(self):
        """ID ile analiz getirme - bulunamadı testi"""
        analysis = self.storage.get_analysis_by_id(999)
        assert analysis is None
    
    def test_get_recent_analyses(self):
        """Son analizleri getirme testi"""
        # 15 analiz oluştur
        for i in range(15):
            result = AnalysisResult(
                summary=f"Test {i}",
                suggestions=[],
                issues=[],
                security_concerns=[],
                timestamp=datetime.now()
            )
            self.storage.save_analysis(f"test{i}.py", f"code{i}", result)
        
        # Son 10 analizi getir
        recent = self.storage.get_recent_analyses(limit=10)
        assert len(recent) == 10
        assert recent[-1]["filename"] == "test14.py"  # En son eklenen
    
    def test_get_recent_analyses_empty(self):
        """Boş geçmiş testi"""
        recent = self.storage.get_recent_analyses()
        assert recent == []
    
    def test_delete_analysis_success(self):
        """Başarılı analiz silme testi"""
        result = AnalysisResult(
            summary="Test",
            suggestions=[],
            issues=[],
            security_concerns=[],
            timestamp=datetime.now()
        )
        
        self.storage.save_analysis("test.py", "code", result)
        
        success = self.storage.delete_analysis(1)
        assert success is True
        
        # Silindiğini kontrol et
        analysis = self.storage.get_analysis_by_id(1)
        assert analysis is None
    
    def test_delete_analysis_not_found(self):
        """Analiz silme - bulunamadı testi"""
        success = self.storage.delete_analysis(999)
        assert success is False
    
    def test_clear_all_analyses(self):
        """Tüm analizleri temizleme testi"""
        # Birkaç analiz ekle
        for i in range(3):
            result = AnalysisResult(
                summary=f"Test {i}",
                suggestions=[],
                issues=[],
                security_concerns=[],
                timestamp=datetime.now()
            )
            self.storage.save_analysis(f"test{i}.py", f"code{i}", result)
        
        success = self.storage.clear_all_analyses()
        assert success is True
        
        # Temizlendiğini kontrol et
        with open(self.test_storage_file, 'r') as f:
            analyses = json.load(f)
            assert analyses == []
    
    def test_get_statistics(self):
        """İstatistik hesaplama testi"""
        # Test analizleri oluştur
        result1 = AnalysisResult(
            summary="Test 1",
            suggestions=["Suggestion 1", "Suggestion 2"],
            issues=["Issue 1"],
            security_concerns=["Security 1"],
            timestamp=datetime.now()
        )
        
        result2 = AnalysisResult(
            summary="Test 2",
            suggestions=["Suggestion 3"],
            issues=["Issue 2", "Issue 3"],
            security_concerns=[],
            timestamp=datetime.now()
        )
        
        self.storage.save_analysis("test1.py", "code1", result1)
        self.storage.save_analysis("test2.py", "code2", result2)
        
        stats = self.storage.get_statistics()
        
        assert stats["total_analyses"] == 2
        assert stats["total_suggestions"] == 3
        assert stats["total_issues"] == 3
        assert stats["total_security_concerns"] == 1
        assert stats["average_suggestions_per_analysis"] == 1.5
        assert stats["average_issues_per_analysis"] == 1.5
    
    def test_get_statistics_empty(self):
        """Boş istatistik testi"""
        stats = self.storage.get_statistics()
        
        assert stats["total_analyses"] == 0
        assert stats["total_suggestions"] == 0
        assert stats["total_issues"] == 0
        assert stats["total_security_concerns"] == 0
        assert stats["average_suggestions_per_analysis"] == 0
        assert stats["average_issues_per_analysis"] == 0
    
    def test_load_analyses_file_not_found(self):
        """Dosya bulunamadı durumu testi"""
        # Mevcut dosyayı sil
        os.remove(self.test_storage_file)
        
        analyses = self.storage._load_analyses()
        assert analyses == []
    
    def test_load_analyses_invalid_json(self):
        """Geçersiz JSON durumu testi"""
        # Geçersiz JSON yaz
        with open(self.test_storage_file, 'w') as f:
            f.write("invalid json")
        
        analyses = self.storage._load_analyses()
        assert analyses == []
    
    def test_save_analyses_creates_directory(self):
        """Dizin oluşturma testi"""
        # Alt dizin oluştur
        sub_dir = os.path.join(self.temp_dir, "subdir")
        storage_file = os.path.join(sub_dir, "test.json")
        
        storage = AnalysisStorage(storage_file)
        
        # Dizinin oluşturulduğunu kontrol et
        assert os.path.exists(sub_dir)
        assert os.path.exists(storage_file)

class TestStorageIntegration:
    """Storage entegrasyon testleri"""
    
    def test_full_workflow(self):
        """Tam workflow testi"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            storage_file = f.name
        
        try:
            storage = AnalysisStorage(storage_file)
            
            # Analiz oluştur
            result = AnalysisResult(
                summary="Integration test",
                suggestions=["Add error handling"],
                issues=["No input validation"],
                security_concerns=["SQL injection possible"],
                timestamp=datetime.now()
            )
            
            # Kaydet
            success = storage.save_analysis("integration_test.py", "def test(): pass", result)
            assert success is True
            
            # Getir
            analysis = storage.get_analysis_by_id(1)
            assert analysis is not None
            assert analysis["filename"] == "integration_test.py"
            
            # İstatistikler
            stats = storage.get_statistics()
            assert stats["total_analyses"] == 1
            assert stats["total_suggestions"] == 1
            assert stats["total_issues"] == 1
            assert stats["total_security_concerns"] == 1
            
            # Sil
            success = storage.delete_analysis(1)
            assert success is True
            
            # Silindiğini kontrol et
            analysis = storage.get_analysis_by_id(1)
            assert analysis is None
            
        finally:
            if os.path.exists(storage_file):
                os.remove(storage_file)

if __name__ == "__main__":
    pytest.main([__file__]) 