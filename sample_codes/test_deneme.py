#!/usr/bin/env python3
"""
Test dosyası - Kod analizi için
"""

def hello_world():
    """Basit bir selamlama fonksiyonu"""
    print("Merhaba Dünya!")
    return "Hello World!"

def calculate_sum(a, b):
    """İki sayıyı toplar"""
    result = a + b
    print(f"Toplam: {result}")
    return result

def divide_numbers(x, y):
    """İki sayıyı böler"""
    if y == 0:
        print("Hata: Sıfıra bölme!")
        return None
    return x / y

# Ana fonksiyon
if __name__ == "__main__":
    hello_world()
    calculate_sum(5, 3)
    divide_numbers(10, 2) 