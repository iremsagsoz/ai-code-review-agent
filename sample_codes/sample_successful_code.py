#!/usr/bin/env python3
"""
Basit Hesap Makinesi Uygulaması

Bu modül temel matematik işlemlerini gerçekleştiren
bir hesap makinesi uygulamasıdır.

Author: Test User
Date: 2024-07-31
Version: 1.0.0
"""

import logging
from typing import Union, Optional
from dataclasses import dataclass
from enum import Enum

# Logging konfigürasyonu
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OperationType(Enum):
    """Desteklenen matematik işlemleri"""
    ADD = "add"
    SUBTRACT = "subtract"
    MULTIPLY = "multiply"
    DIVIDE = "divide"
    POWER = "power"


@dataclass
class CalculationResult:
    """Hesaplama sonucunu temsil eden veri sınıfı"""
    operation: str
    operand1: float
    operand2: float
    result: float
    success: bool
    error_message: Optional[str] = None


class Calculator:
    """Hesap makinesi sınıfı"""
    
    def __init__(self, name: str = "Default Calculator"):
        """
        Hesap makinesi başlatıcısı
        
        Args:
            name: Hesap makinesi adı
        """
        self.name = name
        self.history: list[CalculationResult] = []
        logger.info(f"Hesap makinesi başlatıldı: {name}")
    
    def add(self, a: Union[int, float], b: Union[int, float]) -> CalculationResult:
        """
        İki sayıyı toplar
        
        Args:
            a: İlk sayı
            b: İkinci sayı
            
        Returns:
            CalculationResult: Toplama sonucu
        """
        try:
            result = float(a) + float(b)
            calc_result = CalculationResult(
                operation="add",
                operand1=float(a),
                operand2=float(b),
                result=result,
                success=True
            )
            self._add_to_history(calc_result)
            logger.info(f"Toplama işlemi: {a} + {b} = {result}")
            return calc_result
        except (ValueError, TypeError) as e:
            error_result = CalculationResult(
                operation="add",
                operand1=float(a) if isinstance(a, (int, float)) else 0,
                operand2=float(b) if isinstance(b, (int, float)) else 0,
                result=0.0,
                success=False,
                error_message=f"Toplama hatası: {str(e)}"
            )
            logger.error(f"Toplama hatası: {e}")
            return error_result
    
    def subtract(self, a: Union[int, float], b: Union[int, float]) -> CalculationResult:
        """
        İki sayıyı çıkarır
        
        Args:
            a: İlk sayı
            b: İkinci sayı
            
        Returns:
            CalculationResult: Çıkarma sonucu
        """
        try:
            result = float(a) - float(b)
            calc_result = CalculationResult(
                operation="subtract",
                operand1=float(a),
                operand2=float(b),
                result=result,
                success=True
            )
            self._add_to_history(calc_result)
            logger.info(f"Çıkarma işlemi: {a} - {b} = {result}")
            return calc_result
        except (ValueError, TypeError) as e:
            error_result = CalculationResult(
                operation="subtract",
                operand1=float(a) if isinstance(a, (int, float)) else 0,
                operand2=float(b) if isinstance(b, (int, float)) else 0,
                result=0.0,
                success=False,
                error_message=f"Çıkarma hatası: {str(e)}"
            )
            logger.error(f"Çıkarma hatası: {e}")
            return error_result
    
    def multiply(self, a: Union[int, float], b: Union[int, float]) -> CalculationResult:
        """
        İki sayıyı çarpar
        
        Args:
            a: İlk sayı
            b: İkinci sayı
            
        Returns:
            CalculationResult: Çarpma sonucu
        """
        try:
            result = float(a) * float(b)
            calc_result = CalculationResult(
                operation="multiply",
                operand1=float(a),
                operand2=float(b),
                result=result,
                success=True
            )
            self._add_to_history(calc_result)
            logger.info(f"Çarpma işlemi: {a} * {b} = {result}")
            return calc_result
        except (ValueError, TypeError) as e:
            error_result = CalculationResult(
                operation="multiply",
                operand1=float(a) if isinstance(a, (int, float)) else 0,
                operand2=float(b) if isinstance(b, (int, float)) else 0,
                result=0.0,
                success=False,
                error_message=f"Çarpma hatası: {str(e)}"
            )
            logger.error(f"Çarpma hatası: {e}")
            return error_result
    
    def divide(self, a: Union[int, float], b: Union[int, float]) -> CalculationResult:
        """
        İki sayıyı böler
        
        Args:
            a: Bölünen
            b: Bölen
            
        Returns:
            CalculationResult: Bölme sonucu
            
        Raises:
            ZeroDivisionError: Sıfıra bölme hatası
        """
        try:
            if float(b) == 0:
                raise ZeroDivisionError("Sıfıra bölme hatası")
            
            result = float(a) / float(b)
            calc_result = CalculationResult(
                operation="divide",
                operand1=float(a),
                operand2=float(b),
                result=result,
                success=True
            )
            self._add_to_history(calc_result)
            logger.info(f"Bölme işlemi: {a} / {b} = {result}")
            return calc_result
        except ZeroDivisionError as e:
            error_result = CalculationResult(
                operation="divide",
                operand1=float(a),
                operand2=float(b),
                result=0.0,
                success=False,
                error_message=f"Sıfıra bölme hatası: {str(e)}"
            )
            logger.error(f"Sıfıra bölme hatası: {e}")
            return error_result
        except (ValueError, TypeError) as e:
            error_result = CalculationResult(
                operation="divide",
                operand1=float(a) if isinstance(a, (int, float)) else 0,
                operand2=float(b) if isinstance(b, (int, float)) else 0,
                result=0.0,
                success=False,
                error_message=f"Bölme hatası: {str(e)}"
            )
            logger.error(f"Bölme hatası: {e}")
            return error_result
    
    def power(self, base: Union[int, float], exponent: Union[int, float]) -> CalculationResult:
        """
        Üs alma işlemi
        
        Args:
            base: Taban
            exponent: Üs
            
        Returns:
            CalculationResult: Üs alma sonucu
        """
        try:
            result = float(base) ** float(exponent)
            calc_result = CalculationResult(
                operation="power",
                operand1=float(base),
                operand2=float(exponent),
                result=result,
                success=True
            )
            self._add_to_history(calc_result)
            logger.info(f"Üs alma işlemi: {base} ^ {exponent} = {result}")
            return calc_result
        except (ValueError, TypeError) as e:
            error_result = CalculationResult(
                operation="power",
                operand1=float(base) if isinstance(base, (int, float)) else 0,
                operand2=float(exponent) if isinstance(exponent, (int, float)) else 0,
                result=0.0,
                success=False,
                error_message=f"Üs alma hatası: {str(e)}"
            )
            logger.error(f"Üs alma hatası: {e}")
            return error_result
    
    def _add_to_history(self, result: CalculationResult) -> None:
        """
        Hesaplama sonucunu geçmişe ekler
        
        Args:
            result: Hesaplama sonucu
        """
        self.history.append(result)
        # Geçmişi 100 işlemle sınırla
        if len(self.history) > 100:
            self.history.pop(0)
    
    def get_history(self) -> list[CalculationResult]:
        """
        Hesaplama geçmişini döndürür
        
        Returns:
            list[CalculationResult]: Hesaplama geçmişi
        """
        return self.history.copy()
    
    def clear_history(self) -> None:
        """Hesaplama geçmişini temizler"""
        self.history.clear()
        logger.info("Hesaplama geçmişi temizlendi")
    
    def get_statistics(self) -> dict[str, Union[int, float]]:
        """
        Hesaplama istatistiklerini döndürür
        
        Returns:
            dict: İstatistikler
        """
        if not self.history:
            return {
                "total_operations": 0,
                "successful_operations": 0,
                "failed_operations": 0,
                "success_rate": 0.0
            }
        
        total = len(self.history)
        successful = sum(1 for result in self.history if result.success)
        failed = total - successful
        success_rate = (successful / total) * 100 if total > 0 else 0.0
        
        return {
            "total_operations": total,
            "successful_operations": successful,
            "failed_operations": failed,
            "success_rate": success_rate
        }


def main():
    """Ana fonksiyon - hesap makinesi demo"""
    print("=== Basit Hesap Makinesi Demo ===\n")
    
    # Hesap makinesi oluştur
    calc = Calculator("Demo Calculator")
    
    # Test işlemleri
    test_operations = [
        (calc.add, 10, 5, "10 + 5"),
        (calc.subtract, 10, 3, "10 - 3"),
        (calc.multiply, 4, 7, "4 * 7"),
        (calc.divide, 15, 3, "15 / 3"),
        (calc.power, 2, 8, "2 ^ 8"),
        (calc.divide, 10, 0, "10 / 0"),  # Hata testi
    ]
    
    for operation, a, b, description in test_operations:
        print(f"İşlem: {description}")
        result = operation(a, b)
        
        if result.success:
            print(f"Sonuç: {result.result}")
        else:
            print(f"Hata: {result.error_message}")
        print("-" * 30)
    
    # İstatistikleri göster
    stats = calc.get_statistics()
    print("\n=== İstatistikler ===")
    print(f"Toplam işlem: {stats['total_operations']}")
    print(f"Başarılı: {stats['successful_operations']}")
    print(f"Başarısız: {stats['failed_operations']}")
    print(f"Başarı oranı: {stats['success_rate']:.1f}%")
    
    # Geçmişi göster
    print("\n=== Son 3 İşlem ===")
    for i, result in enumerate(calc.get_history()[-3:], 1):
        if result.success:
            print(f"{i}. {result.operation}: {result.operand1} {result.operand2} = {result.result}")
        else:
            print(f"{i}. {result.operation}: HATA - {result.error_message}")


if __name__ == "__main__":
    main() 