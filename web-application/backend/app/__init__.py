from flask import Flask
from flask_cors import CORS
from config.database import init_database
from config.settings import DevelopmentConfig

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(DevelopmentConfig)
    
    # Enable CORS for both common frontend ports
    CORS(app, origins=[
        "http://localhost:8080",
        "http://localhost:8081", 
        "http://127.0.0.1:8080",
        "http://127.0.0.1:8081"
    ])
    
    # Initialize database
    with app.app_context():
        init_database()
        # Create prediction table
        from app.models.prediction import Prediction
        Prediction.create_table()
    
    # Register blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.crypto_routes import crypto_bp
    from app.routes.health_routes import health_bp
    from app.routes.ml_routes import ml_routes
    from app.routes.prediction_routes import prediction_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(crypto_bp, url_prefix='/api')
    app.register_blueprint(health_bp, url_prefix='/api')
    app.register_blueprint(ml_routes, url_prefix='/api/ml')
    app.register_blueprint(prediction_bp, url_prefix='/api')
    
    return app