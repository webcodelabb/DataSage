#!/usr/bin/env python3
"""
Setup script for DATASAGE
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_banner():
    """Print the DATASAGE banner"""
    print("""
🧠 DATASAGE - AI Data Analysis Agent
=====================================
An intelligent data analysis agent built with FastAPI and LangChain
    """)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        sys.exit(1)

def create_env_file():
    """Create .env file from template"""
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if env_file.exists():
        print("ℹ️ .env file already exists")
        return
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("⚠️ Please edit .env file with your OpenAI API key")
    else:
        print("❌ env.example file not found")

def create_directories():
    """Create necessary directories"""
    directories = ["data", "logs"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    print("✅ Created necessary directories")

def check_openai_key():
    """Check if OpenAI API key is set"""
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("⚠️ OpenAI API key not set")
        print("Please edit .env file and add your OpenAI API key")
        return False
    else:
        print("✅ OpenAI API key found")
        return True

def test_imports():
    """Test if all imports work"""
    print("🔍 Testing imports...")
    try:
        import fastapi
        import langchain
        import pandas
        import matplotlib
        import seaborn
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Create directories
    create_directories()
    
    # Create .env file
    create_env_file()
    
    # Test imports
    if not test_imports():
        print("❌ Setup failed due to import errors")
        sys.exit(1)
    
    # Check OpenAI key
    check_openai_key()
    
    print("\n🎉 Setup completed!")
    print("\nNext steps:")
    print("1. Edit .env file with your OpenAI API key")
    print("2. Start the server: uvicorn main:app --reload")
    print("3. Open http://localhost:8000/docs for API documentation")
    print("4. Open frontend.html in your browser for the web interface")
    print("5. Run test_datasage.py to verify everything works")

if __name__ == "__main__":
    main()
