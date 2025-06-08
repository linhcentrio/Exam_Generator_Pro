#!/usr/bin/env python3
""" Setup script for Exam Generator Pro v2.0 """

import os
import sys
import subprocess
from pathlib import Path
import sqlite3

def create_directories():
    """Create necessary directories"""
    directories = [
        "data",
        "logs", 
        "data/chromadb",
        ".streamlit"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    
    try:
        # Install core requirements
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        
        # Try to install optional dependencies
        optional_deps = [
            "weasyprint",
            "python-docx"
        ]
        
        for dep in optional_deps:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
                print(f"✅ Optional dependency installed: {dep}")
            except subprocess.CalledProcessError:
                print(f"⚠️  Optional dependency failed: {dep}")
                
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    
    return True

def initialize_database():
    """Initialize SQLite database"""
    print("🗄️  Initializing database...")
    
    try:
        # Import and initialize database
        from database import Database
        db = Database()
        print("✅ Database initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

def create_config_files():
    """Create configuration files if they don't exist"""
    print("⚙️  Creating configuration files...")
    
    # Create secrets template if not exists
    secrets_path = Path(".streamlit/secrets.toml")
    if not secrets_path.exists():
        secrets_content = '''# OpenAI API Configuration
OPENAI_TOKEN = "your_openai_api_key_here"

# Database Configuration  
DATABASE_PATH = "data/exam_system.db"

# Application Settings
DEBUG_MODE = false
CACHE_TTL = 300
'''
        secrets_path.write_text(secrets_content)
        print("✅ Created secrets.toml template")
    
    # Create config.toml
    config_path = Path(".streamlit/config.toml")
    if not config_path.exists():
        config_content = '''[global]
developmentMode = false

[server]
port = 8501
enableCORS = false
maxUploadSize = 200

[theme]
primaryColor = "#667eea"
backgroundColor = "#ffffff"
'''
        config_path.write_text(config_content)
        print("✅ Created config.toml")

def run_tests():
    """Run basic system tests"""
    print("🧪 Running system tests...")
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Database connection
    total_tests += 1
    try:
        from database import Database
        db = Database()
        tests_passed += 1
        print("✅ Database test passed")
    except Exception as e:
        print(f"❌ Database test failed: {e}")
    
    # Test 2: AI Generator (without API key)
    total_tests += 1
    try:
        from ai_generator import AIGenerator
        ai = AIGenerator()
        tests_passed += 1
        print("✅ AI Generator test passed")
    except Exception as e:
        print(f"❌ AI Generator test failed: {e}")
    
    # Test 3: RAG System
    total_tests += 1
    try:
        from rag_system import RAGSystem
        rag = RAGSystem()
        tests_passed += 1
        print("✅ RAG System test passed")
    except Exception as e:
        print(f"❌ RAG System test failed: {e}")
    
    print(f"🎯 Tests completed: {tests_passed}/{total_tests} passed")
    return tests_passed == total_tests

def main():
    """Main setup function"""
    print("🚀 Exam Generator Pro v2.0 Setup")
    print("=" * 50)
    
    # Step 1: Create directories
    create_directories()
    print()
    
    # Step 2: Install dependencies
    if not install_dependencies():
        print("❌ Setup failed at dependency installation")
        return False
    print()
    
    # Step 3: Create config files
    create_config_files()
    print()
    
    # Step 4: Initialize database
    if not initialize_database():
        print("❌ Setup failed at database initialization")
        return False
    print()
    
    # Step 5: Run tests
    tests_passed = run_tests()
    print()
    
    # Final summary
    print("=" * 50)
    if tests_passed:
        print("🎉 Setup completed successfully!")
        print()
        print("📝 Next steps:")
        print("1. Add your OpenAI API key to .streamlit/secrets.toml")
        print("2. Run: streamlit run main.py")
        print("3. Open http://localhost:8501 in your browser")
        print()
        print("🔑 Demo login: username=demo, password=demo123")
    else:
        print("⚠️  Setup completed with warnings")
        print("Some tests failed, but the system should still work")
    
    return True

if __name__ == "__main__":
    main()
