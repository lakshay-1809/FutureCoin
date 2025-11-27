import requests
import time
import datetime
from flask import current_app

# Global cache for crypto prices to prevent API rate limiting
crypto_cache = {
    'data': None,
    'timestamp': 0
}

class CryptoService:
    """Service for handling cryptocurrency price data from Binance API (same as ML models)"""
    
    @staticmethod
    def get_cache_duration():
        """Get cache duration from config"""
        return current_app.config.get('CRYPTO_CACHE_DURATION', 300)
    
    @staticmethod
    def get_crypto_prices():
        """Fetch real-time cryptocurrency prices from Binance API with caching (same source as ML models)"""
        current_time = time.time()
        cache_duration = CryptoService.get_cache_duration()
        
        # Check if we have cached data that's still valid
        if (crypto_cache['data'] is not None and 
            current_time - crypto_cache['timestamp'] < cache_duration):
            print(f"Using cached crypto data (age: {int(current_time - crypto_cache['timestamp'])}s)")
            return crypto_cache['data']
        
        try:
            print("Fetching fresh crypto data from Binance API...")
            
            # Binance symbols (same as ML training data)
            binance_symbols = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'DOTUSDT', 'LINKUSDT', 'LTCUSDT']
            symbol_names = {
                'BTCUSDT': {'symbol': 'BTC', 'name': 'Bitcoin'},
                'ETHUSDT': {'symbol': 'ETH', 'name': 'Ethereum'},
                'SOLUSDT': {'symbol': 'SOL', 'name': 'Solana'},
                'DOTUSDT': {'symbol': 'DOT', 'name': 'Polkadot'},
                'LINKUSDT': {'symbol': 'LINK', 'name': 'Chainlink'},
                'LTCUSDT': {'symbol': 'LTC', 'name': 'Litecoin'}
            }
            
            # USD to INR conversion rate (same as ML models)
            usd_to_inr = 88.70
            
            # Fetch 24h ticker data from Binance
            url = "https://api.binance.com/api/v3/ticker/24hr"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            all_tickers = response.json()
            crypto_data = []
            
            for ticker in all_tickers:
                if ticker['symbol'] in binance_symbols:
                    symbol_info = symbol_names[ticker['symbol']]
                    current_price = float(ticker['lastPrice']) * usd_to_inr
                    price_change = float(ticker['priceChangePercent'])
                    
                    crypto_data.append({
                        'symbol': symbol_info['symbol'],
                        'name': symbol_info['name'],
                        'price': f"₹{current_price:,.2f}",
                        'price_numeric': current_price,
                        'change': f"{'+' if price_change >= 0 else ''}{price_change:.2f}%",
                        'change_numeric': price_change,
                        'isPositive': price_change >= 0,
                        'volume': f"₹{float(ticker['volume']) * current_price / 10**7:.1f}B",  # Simplified volume
                        'market_cap': None  # Binance doesn't provide market cap
                    })
            
            # Sort by symbol for consistency
            crypto_data.sort(key=lambda x: x['symbol'])
            
            # Update cache
            crypto_cache['data'] = crypto_data
            crypto_cache['timestamp'] = current_time
            
            print(f"Successfully fetched and cached {len(crypto_data)} cryptocurrencies from Binance")
            return crypto_data
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching crypto prices from Binance: {e}")
            
            # If we have stale cached data, use it as fallback
            if crypto_cache['data'] is not None:
                print("Using stale cached data due to API error")
                return crypto_cache['data']
                
            return None
        except Exception as e:
            print(f"Unexpected error in crypto service: {e}")
            
            # If we have stale cached data, use it as fallback
            if crypto_cache['data'] is not None:
                print("Using stale cached data due to unexpected error")
                return crypto_cache['data']
                
            return None
    
    @staticmethod
    def get_cache_info():
        """Get cache information for API responses"""
        current_time = time.time()
        cache_duration = CryptoService.get_cache_duration()
        cache_age = int(current_time - crypto_cache['timestamp']) if crypto_cache['data'] else None
        is_cached = cache_age is not None and cache_age < cache_duration
        
        if is_cached:
            cache_expires_in = cache_duration - (current_time - crypto_cache['timestamp'])
            next_refresh = int(max(cache_expires_in, 0))
        else:
            next_refresh = None
        
        return {
            'cached': is_cached,
            'cache_age': cache_age,
            'next_refresh': next_refresh
        }
    
    @staticmethod
    def get_fallback_data():
        """Get fallback data when Binance API is unavailable"""
        # Using Binance-consistent pricing (USD * 88.70)
        return [
            {"symbol": "BTC", "name": "Bitcoin", "price": "₹58,47,392.50", "change": "+2.45%", "isPositive": True, "volume": "₹28.5B"},
            {"symbol": "ETH", "name": "Ethereum", "price": "₹2,45,678.90", "change": "+1.82%", "isPositive": True, "volume": "₹12.3B"},
            {"symbol": "SOL", "name": "Solana", "price": "₹8,456.20", "change": "-0.54%", "isPositive": False, "volume": "₹4.2B"},
            {"symbol": "DOT", "name": "Polkadot", "price": "₹1,234.56", "change": "+3.12%", "isPositive": True, "volume": "₹2.1B"},
            {"symbol": "LINK", "name": "Chainlink", "price": "₹2,345.67", "change": "+1.23%", "isPositive": True, "volume": "₹1.8B"},
            {"symbol": "LTC", "name": "Litecoin", "price": "₹7,890.12", "change": "-1.45%", "isPositive": False, "volume": "₹1.5B"}
        ]