#!/usr/bin/env python3
"""Quick fix for upload issues"""

import subprocess
import sys
import os

def install_basic_deps():
    """Install basic text processing only"""
    try:
        # Just ensure basic packages
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "streamlit"])
        print("✅ Streamlit updated")
        return True
    except:
        print("❌ Failed to update dependencies")
        return False

def check_secrets():
    """Check if secrets.toml exists"""
    secrets_path = ".streamlit/secrets.toml"
    if not os.path.exists(secrets_path):
        print("⚠️ Missing secrets.toml")
        return False
    
    try:
        with open(secrets_path, 'r') as f:
            content = f.read()
            if "OPENAI_TOKEN" in content and "your_openai_api_key_here" not in content:
                print("✅ OpenAI API key configured")
                return True
            else:
                print("❌ OpenAI API key not configured properly")
                return False
    except:
        print("❌ Cannot read secrets.toml")
        return False

def main():
    print("🔧 Quick Fix for Upload Issues")
    print("=" * 40)
    
    # Check basics
    install_basic_deps()
    check_secrets()
    
    print("\n📝 Manual Steps:")
    print("1. Update exam_system.py with the new code above")
    print("2. Restart the Streamlit app")
    print("3. Test upload with text input first")
    print("4. If working, install PyPDF2 for PDF support:")
    print("   pip install PyPDF2 python-docx")

if __name__ == "__main__":
    main()
