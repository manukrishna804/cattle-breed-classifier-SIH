#!/usr/bin/env python3
"""
Main application runner for Indian Cattle Breed Classifier
This script handles the proper import paths and starts the FastAPI application
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "backend"))

# Set environment variables
os.environ.setdefault("PYTHONPATH", str(current_dir))

if __name__ == "__main__":
    import uvicorn
    from backend.main import app
    
    # Run the application
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


