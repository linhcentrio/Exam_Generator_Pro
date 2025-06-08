#!/usr/bin/env python3
"""Install optional dependencies for document processing"""

import subprocess
import sys

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Failed to install {package}")
        return False

def main():
    """Install all document processing dependencies"""
    packages = [
        "PyPDF2>=3.0.0",
        "python-docx>=0.8.11", 
        "python-pptx>=0.6.21",
        "pdfplumber>=0.9.0"
    ]
    
    print("📦 Installing document processing dependencies...")
    
    success_count = 0
    for package in packages:
        if install_package(package):
            success_count += 1
    
    print(f"\n🎯 Installation complete: {success_count}/{len(packages)} packages installed")
    
    if success_count == len(packages):
        print("✅ All dependencies installed successfully!")
    else:
        print("⚠️ Some packages failed to install. Upload may work with limited functionality.")

if __name__ == "__main__":
    main()
