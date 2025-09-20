#!/usr/bin/env python3
"""
Setup script for Indian Cattle Breed Classifier
This script helps install dependencies and set up the application
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def main():
    print("🚀 Setting up Indian Cattle Breed Classifier...")
    
    # Check Python version
    if sys.version_info < (3, 9):
        print("❌ Python 3.9 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Install Python dependencies
    if not run_command("pip install -r requirements-simple.txt", "Installing Python dependencies"):
        print("⚠️  Some dependencies failed to install. Trying with pip install --upgrade...")
        run_command("pip install --upgrade pip", "Upgrading pip")
        run_command("pip install -r requirements-simple.txt", "Installing Python dependencies (retry)")
    
    # Install Node.js dependencies (if Node.js is available)
    if Path("frontend/package.json").exists():
        if not run_command("cd frontend && npm install", "Installing Node.js dependencies"):
            print("⚠️  Node.js dependencies installation failed. Make sure Node.js is installed.")
    
    # Create necessary directories
    directories = ["models", "data", "logs", "frontend/dist"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    if not env_file.exists():
        env_content = """# Environment variables for Cattle Breed Classifier
MONGODB_URL=mongodb://localhost:27017/cattle_classifier
REDIS_URL=redis://localhost:6379
PORT=8000
PYTHONPATH=.
"""
        env_file.write_text(env_content)
        print("✅ Created .env file")
    
    print("\n🎉 Setup completed!")
    print("\n📋 Next steps:")
    print("1. Start MongoDB: docker run -d -p 27017:27017 mongo:6.0")
    print("2. Run the application: python run_app.py")
    print("3. Access at: http://localhost:8000")
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()


