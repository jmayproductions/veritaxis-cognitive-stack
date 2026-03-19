"""
YES_CHEF API Server
Run with: python api_server.py
"""

import uvicorn
from api.app import app

if __name__ == "__main__":
    print("=" * 60)
    print("Starting YES_CHEF API Server")
    print("=" * 60)
    print("Documentation: http://localhost:8000/docs")
    print("API Root: http://localhost:8000")
    print("=" * 60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
