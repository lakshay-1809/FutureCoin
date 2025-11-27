#!/usr/bin/env python3
"""
FutureCoin Backend API
======================

A Flask-based REST API for cryptocurrency price prediction with user authentication.

Features:
- User registration and authentication with session-based security
- Real-time cryptocurrency price fetching with caching
- Rate-limited API calls to prevent hitting CoinGecko limits
- Proper MVC architecture with separated concerns

Author: FutureCoin Team
Version: 2.0.0
"""

import os
from app import create_app

# Create Flask application
app = create_app()

if __name__ == '__main__':
    # Get environment
    env = os.getenv('FLASK_ENV', 'development')
    
    # Development settings
    if env == 'development':
        print("🚀 Starting FutureCoin Auth API server...")
        print("📡 Environment: Development")
        print("🔒 Debug mode: ON")
        print("🌐 CORS enabled for localhost:8080, 8081")
        print("💾 Database: MySQL (futurecoin)")
        print("⚡ Cache duration: 5 minutes")
        print("📊 API: Binance (rate limited)")
        print("-" * 50)
        
        app.run(
            host='0.0.0.0',
            port=5001,
            debug=True,
            threaded=True
        )
    else:
        # Production settings
        print("🚀 Starting FutureCoin Auth API server...")
        print("📡 Environment: Production")
        print("🔒 Debug mode: OFF")
        print("-" * 50)
        
        app.run(
            host='0.0.0.0',
            port=int(os.getenv('PORT', 5001)),
            debug=False,
            threaded=True
        )