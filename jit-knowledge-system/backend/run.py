#!/usr/bin/env python3
"""
run.py - Simple startup script for the backend
"""

import uvicorn

if __name__ == "__main__":
    print("🚀 Starting JIT Knowledge System Backend...")
    print("📚 API docs available at http://localhost:8000/docs")
    print("-" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
