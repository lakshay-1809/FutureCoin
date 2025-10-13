from flask import Blueprint, jsonify
import datetime

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'FutureCoin Auth API is running',
        'timestamp': datetime.datetime.utcnow().isoformat(),
        'version': '2.0.0'
    })