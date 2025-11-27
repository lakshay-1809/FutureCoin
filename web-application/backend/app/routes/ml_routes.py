from flask import Blueprint, request, jsonify
from app.services.ml_prediction_service import ml_service
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ml_routes = Blueprint('ml_routes', __name__)

@ml_routes.route('/predict', methods=['POST'])
def predict_crypto():
    """
    Generate ML-based cryptocurrency price predictions
    
    Expected JSON payload:
    {
        "symbol": "BTC",
        "period": "1h" or "1d", 
        "duration": 5
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
            
        symbol = data.get('symbol', '').upper()
        period = data.get('period', '1d')
        duration = data.get('duration', 5)
        
        # Validate inputs
        if not symbol:
            return jsonify({"error": "Symbol is required"}), 400
            
        if symbol not in ['BTC', 'ETH', 'SOL', 'DOT', 'LINK', 'LTC']:
            return jsonify({"error": f"Unsupported symbol: {symbol}. Supported: BTC, ETH, SOL, DOT, LINK, LTC"}), 400
            
        if period not in ['1h', '1d']:
            return jsonify({"error": "Period must be '1h' or '1d'"}), 400
            
        if not isinstance(duration, int) or duration < 1:
            return jsonify({"error": "Duration must be a positive integer"}), 400
            
        # Set reasonable limits
        max_duration = 24 if period == '1h' else 30
        if duration > max_duration:
            return jsonify({"error": f"Maximum duration for {period} is {max_duration}"}), 400
            
        logger.info(f"Generating prediction for {symbol} ({period}) for {duration} periods")
        
        # Generate prediction
        result = ml_service.predict_crypto_prices(symbol, period, duration)
        
        if 'error' in result:
            logger.error(f"Prediction failed: {result['error']}")
            return jsonify(result), 500
            
        logger.info(f"Successfully generated prediction for {symbol}")
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error in predict_crypto: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@ml_routes.route('/available-models', methods=['GET'])
def get_available_models():
    """
    Get list of available models and their supported intervals
    """
    try:
        models = {
            'supported_symbols': ['BTC', 'ETH', 'SOL', 'DOT', 'LINK', 'LTC'],
            'supported_intervals': ['1h', '1d'],
            'max_duration': {
                '1h': 24,
                '1d': 30
            },
            'description': 'LSTM-based cryptocurrency price prediction models'
        }
        
        return jsonify(models), 200
        
    except Exception as e:
        logger.error(f"Error in get_available_models: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@ml_routes.route('/health', methods=['GET'])
def ml_health_check():
    """
    Health check for ML prediction service
    """
    try:
        # Test if we can load a model (BTC daily as example)
        model, scaler = ml_service.load_model_and_scaler('BTC', '1d')
        
        if model is not None and scaler is not None:
            status = "healthy"
            message = "ML prediction service is operational"
        else:
            status = "degraded"
            message = "Some models may not be available"
            
        return jsonify({
            "status": status,
            "message": message,
            "models_path": ml_service.models_base_path
        }), 200
        
    except Exception as e:
        logger.error(f"ML health check failed: {str(e)}")
        return jsonify({
            "status": "unhealthy",
            "message": f"ML service error: {str(e)}"
        }), 500