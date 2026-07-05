# Hatalı Python Kodu - Test İçin
# Bu kodda kasıtlı olarak hatalar ve güvenlik açıkları var

import os
import sys

def calculate_average(numbers):
    # Hata: Boş liste kontrolü yok
    total = sum(numbers)
    average = total / len(numbers)  # ZeroDivisionError riski
    return average

def process_user_input():
    # Güvenlik açığı: Input validation yok
    user_input = input("Enter a command: ")
    # Tehlikeli: eval kullanımı
    result = eval(user_input)  # Güvenlik riski!
    return result

def read_file(filename):
    # Hata: File handling eksik
    file = open(filename, 'r')  # File close edilmiyor
    content = file.read()
    return content

def divide_numbers(a, b):
    # Hata: Exception handling yok
    return a / b  # ZeroDivisionError riski

def main():
    # Hata: Global değişken kullanımı
    global_var = 42
    
    # Hata: Undefined variable
    print(undefined_variable)  # NameError
    
    # Hata: Syntax hatası (eksik parantez)
    if True
        print("This will cause a syntax error")
    
    # Hata: Indentation hatası
    for i in range(5):
    print(i)  # IndentationError
    
    # Güvenlik açığı: Hardcoded credentials
    password = "admin123"  # Güvenlik riski
    api_key = "sk-1234567890abcdef"  # Güvenlik riski
    
    # Hata: Unused import
    import math  # Kullanılmıyor
    
    # Hata: Unused variable
    unused_var = "This is never used"
    
    # Hata: Magic number
    if len(numbers) > 10:  # Magic number
        pass
    
    # Hata: Long function (çok uzun)
    # ... (çok fazla kod)
    
    return "Success"

if __name__ == "__main__":
    main() 