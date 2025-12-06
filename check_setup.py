#!/usr/bin/env python
"""
Quick start script for Car Recommendation System
Checks prerequisites and helps with setup
"""

import sys
import os
from pathlib import Path
import subprocess


def print_header(text):
    """Print a section header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def check_python_version():
    """Check if Python version is compatible"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10 or higher required")
        return False
    
    print("✅ Python version OK")
    return True


def check_dependencies():
    """Check if dependencies are installed"""
    print_header("Checking Dependencies")
    
    required = ['streamlit', 'pandas', 'sqlalchemy', 'langchain']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (missing)")
            missing.append(package)
    
    if missing:
        print("\n⚠️  Missing dependencies. Install with:")
        print("   pip install -r requirements.txt")
        return False
    
    print("\n✅ All dependencies installed")
    return True


def check_database():
    """Check if database exists"""
    print_header("Checking Database")
    
    db_path = Path("data/cars.sqlite")
    
    if not db_path.exists():
        print("❌ Database not found")
        print("\n📝 Run ingestion script:")
        print("   python scripts/ingest.py")
        return False
    
    # Check database size
    size_mb = db_path.stat().st_size / (1024 * 1024)
    print(f"✅ Database found ({size_mb:.1f} MB)")
    
    # Count records
    try:
        import sqlite3
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM cars")
        count = cursor.fetchone()[0]
        conn.close()
        print(f"✅ Database contains {count:,} car records")
    except Exception as e:
        print(f"⚠️  Could not verify database: {e}")
    
    return True


def check_llm_backend():
    """Check LLM backend availability"""
    print_header("Checking LLM Backend")
    
    # Check .env file
    env_path = Path(".env")
    if not env_path.exists():
        print("⚠️  No .env file found")
        print("\n📝 Create one from template:")
        print("   cp .env.example .env")
        print("\nOr use mock LLM for testing:")
        print("   echo 'LLM_BACKEND=mock' > .env")
        return False
    
    # Read backend config
    backend = "ollama"  # default
    try:
        with open(".env") as f:
            for line in f:
                if line.startswith("LLM_BACKEND="):
                    backend = line.split("=")[1].strip()
    except:
        pass
    
    print(f"Backend configured: {backend}")
    
    if backend == "ollama":
        # Check if Ollama is available
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                print("✅ Ollama is installed and running")
                output = result.stdout.decode()
                if "phi3:mini" in output:
                    print("✅ phi3:mini model is available")
                    return True
                else:
                    print("⚠️  phi3:mini model not found")
                    print("\n📝 Install model:")
                    print("   ollama pull phi3:mini")
                    return False
            else:
                print("❌ Ollama is not running")
                return False
        except (FileNotFoundError, subprocess.TimeoutExpired):
            print("❌ Ollama not found")
            print("\n📝 Install from: https://ollama.ai")
            return False
    
    elif backend == "llamacpp":
        model_path = "models/phi-3-mini-4k-instruct-q4.gguf"  # default
        try:
            with open(".env") as f:
                for line in f:
                    if line.startswith("MODEL_PATH="):
                        model_path = line.split("=")[1].strip()
        except:
            pass
        
        if Path(model_path).exists():
            size_gb = Path(model_path).stat().st_size / (1024 ** 3)
            print(f"✅ Model found: {model_path} ({size_gb:.1f} GB)")
            return True
        else:
            print(f"❌ Model not found: {model_path}")
            print("\n📝 Download a GGUF model and place in models/")
            return False
    
    elif backend == "mock":
        print("✅ Using mock LLM (for testing)")
        return True
    
    return False


def main():
    """Main check function"""
    print("\n" + "🚗" * 30)
    print("  CAR RECOMMENDATION SYSTEM - SETUP CHECK")
    print("🚗" * 30)
    
    checks = [
        ("Python version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Database", check_database),
        ("LLM backend", check_llm_backend),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"❌ Check failed: {e}")
            results[name] = False
    
    # Summary
    print_header("Summary")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("✅ All checks passed!")
        print("\n🚀 Ready to launch!")
        print("\nRun the app:")
        print("   streamlit run app.py")
        print("\nThen open: http://localhost:8501")
    else:
        print("⚠️  Some checks failed. Fix the issues above and try again.")
        print("\n📚 See SETUP.md for detailed instructions")
    
    print("\n" + "=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
