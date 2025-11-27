from flask import Blueprint, jsonify
import datetime
from app.services.crypto_service import CryptoService

crypto_bp = Blueprint('crypto', __name__)

@crypto_bp.route('/crypto-prices', methods=['GET'])
def get_crypto_prices():
    """API endpoint to get real-time cryptocurrency prices with caching"""
    try:
        crypto_data = CryptoService.get_crypto_prices()
        cache_info = CryptoService.get_cache_info()
        
        if crypto_data is None:
            # Return fallback data if API fails
            fallback_data = CryptoService.get_fallback_data()
            
            return jsonify({
                'success': True,
                'data': fallback_data,
                'message': 'Using fallback data due to API unavailability',
                'cached': False,
                'cache_age': None,
                'next_refresh': None,
                'timestamp': datetime.datetime.utcnow().isoformat()
            })
        
        return jsonify({
            'success': True,
            'data': crypto_data,
            'message': 'Cached data' if cache_info['cached'] else 'Fresh data from CoinGecko API',
            'cached': cache_info['cached'],
            'cache_age': cache_info['cache_age'],
            'next_refresh': cache_info['next_refresh'],
            'timestamp': datetime.datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        print(f"Crypto prices error: {e}")
        return jsonify({
            'success': False,
            'error': f'Failed to fetch crypto prices: {str(e)}',
            'cached': False,
            'timestamp': datetime.datetime.utcnow().isoformat()
        }), 500