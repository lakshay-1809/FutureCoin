import os
import sys
import requests
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import tensorflow as tf
import joblib
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MLPredictionService:
    def __init__(self):
        self.models_base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'model-training'))
        self.usd_to_inr = 88.70  # You can make this configurable
        self.symbol_map = {
            "BTC": "BTCUSDT", "ETH": "ETHUSDT", "SOL": "SOLUSDT", 
            "DOT": "DOTUSDT", "LINK": "LINKUSDT", "LTC": "LTCUSDT"
        }
        
    def get_and_process_data(self, coin="BTC", step="1d", limit=30):
        """Fetch and process cryptocurrency data from Binance API"""
        try:
            symbol = self.symbol_map.get(coin.upper(), "BTCUSDT")
            interval = step

            url = "https://api.binance.com/api/v3/klines"
            params = {
                "symbol": symbol,
                "interval": interval,
                "limit": limit
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            kline = response.json()
            
            df = pd.DataFrame(kline, columns=[
                'Open_Time', 'Open', 'High', 'Low', 'Close', 'Volume',
                'Close_Time', 'Quote_Volume', 'Count', 'Taker_Buy_Volume',
                'Taker_Buy_Quote_Volume', 'Ignore'
            ])

            df['Date_UTC'] = pd.to_datetime(df['Open_Time'], unit='ms')
            df['Date_IST'] = df['Date_UTC'].dt.tz_localize('utc').dt.tz_convert('Asia/Kolkata')
            df['Date'] = df['Date_IST'].dt.strftime('%Y-%m-%d %H:%M:%S')

            df.drop(columns=['Volume','Date_IST','Open_Time','Date_UTC','Close_Time',
                           'Quote_Volume','Count','Taker_Buy_Volume','Taker_Buy_Quote_Volume','Ignore'], 
                   inplace=True)

            price_columns = ['Open', 'High', 'Low', 'Close']
            df[price_columns] = df[price_columns].astype(float) 
            df[['Open', 'High', 'Low', 'Close']] = df[['Open', 'High', 'Low', 'Close']] * self.usd_to_inr
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data for {coin}: {str(e)}")
            return None

    def prepare_data_for_model(self, df, scaler, time_steps=30):
        """Prepare data for model prediction"""
        try:
            df_copy = df.drop(columns=['Date'])
            scaled_data = scaler.transform(df_copy)
            last_sequence = scaled_data[-time_steps:]
            return last_sequence
        except Exception as e:
            logger.error(f"Error preparing data: {str(e)}")
            return None

    def predict_future_price(self, model, last_sequence, scaler, timeframe=5):
        """Generate future price predictions"""
        try:
            future_predictions = []
            current_sequence = last_sequence.copy()

            for _ in range(timeframe):
                next_pred = model.predict(current_sequence.reshape(1, current_sequence.shape[0], current_sequence.shape[1]), verbose=0)
                future_predictions.append(next_pred[0])
                current_sequence = np.vstack([current_sequence[1:], next_pred[0]])

            return scaler.inverse_transform(np.array(future_predictions))
        except Exception as e:
            logger.error(f"Error predicting future prices: {str(e)}")
            return None

    def generate_future_dates(self, last_date, interval, timeframe):
        """Generate future dates for predictions"""
        try:
            interval_map = {
                '1h': timedelta(hours=1),
                '1d': timedelta(days=1)
            }
            delta = interval_map[interval]

            future_dates = []
            current_date = datetime.strptime(last_date, '%Y-%m-%d %H:%M:%S')

            for i in range(timeframe):
                current_date += delta
                future_dates.append(current_date)

            return future_dates
        except Exception as e:
            logger.error(f"Error generating future dates: {str(e)}")
            return []

    def load_model_and_scaler(self, symbol, interval):
        """Load the appropriate model and scaler"""
        try:
            if interval == "1h":
                model_path = os.path.join(self.models_base_path, 'hourly_data_model', f'{symbol}_hourly_model.keras')
                scaler_path = os.path.join(self.models_base_path, 'hourly_data_model', f'{symbol}_hourly_scaler.pkl')
            else:
                model_path = os.path.join(self.models_base_path, 'daily_data_model', f'{symbol}_daily_model.keras')
                scaler_path = os.path.join(self.models_base_path, 'daily_data_model', f'{symbol}_daily_scaler.pkl')

            # Check if files exist
            if not os.path.exists(model_path):
                logger.error(f"Model file not found: {model_path}")
                return None, None
                
            if not os.path.exists(scaler_path):
                logger.error(f"Scaler file not found: {scaler_path}")
                return None, None

            model = tf.keras.models.load_model(model_path)
            scaler = joblib.load(scaler_path)
            
            logger.info(f"Successfully loaded model and scaler for {symbol} ({interval})")
            return model, scaler
            
        except Exception as e:
            logger.error(f"Error loading model/scaler for {symbol} ({interval}): {str(e)}")
            return None, None

    def predict_crypto_prices(self, symbol, interval, duration):
        """
        Main function to predict cryptocurrency prices
        
        Args:
            symbol: Crypto symbol (BTC, ETH, etc.)
            interval: Time interval (1h or 1d)
            duration: Number of periods to predict
            
        Returns:
            Dictionary with predictions and metadata
        """
        try:
            logger.info(f"Starting prediction for {symbol} ({interval}) for {duration} periods")
            
            # Load model and scaler
            model, scaler = self.load_model_and_scaler(symbol, interval)
            if model is None or scaler is None:
                return {"error": f"Model not available for {symbol} ({interval})"}

            # Set appropriate parameters
            limit = 40
            time_steps = 10 if interval == "1h" else 30

            # Fetch and process data
            processed_df = self.get_and_process_data(symbol, interval, limit)
            if processed_df is None or processed_df.empty:
                return {"error": "Failed to fetch historical data"}

            # Prepare data for model
            last_sequence = self.prepare_data_for_model(processed_df, scaler, time_steps)
            if last_sequence is None:
                return {"error": "Failed to prepare data for model"}

            # Generate predictions
            future_predictions = self.predict_future_price(model, last_sequence, scaler, duration)
            if future_predictions is None:
                return {"error": "Failed to generate predictions"}

            # Generate future dates
            future_dates = self.generate_future_dates(
                processed_df['Date'].iloc[-1], interval, duration
            )

            # Prepare response
            predictions_list = []
            for i, (date, pred) in enumerate(zip(future_dates, future_predictions)):
                predictions_list.append({
                    'time': date.strftime('%Y-%m-%d %H:%M:%S'),
                    'time_label': f"+{i+1}{'h' if interval == '1h' else 'd'}",
                    'open': float(pred[0]),
                    'high': float(pred[1]),
                    'low': float(pred[2]),
                    'close': float(pred[3]),
                    'predicted': float(pred[3])  # Use close price as main prediction
                })

            # Add some historical data for context
            historical_data = []
            recent_data = processed_df.tail(5)
            for idx, row in recent_data.iterrows():
                historical_data.append({
                    'time': row['Date'],
                    'time_label': f"-{len(recent_data)-len(historical_data)}{'h' if interval == '1h' else 'd'}" if len(historical_data) < len(recent_data)-1 else "Now",
                    'open': float(row['Open']),
                    'high': float(row['High']),
                    'low': float(row['Low']),
                    'close': float(row['Close']),
                    'price': float(row['Close'])  # Actual price for historical data
                })

            current_price = float(processed_df['Close'].iloc[-1])
            first_pred_close = float(future_predictions[0][3])
            last_pred_close = float(future_predictions[-1][3])

            change_1 = ((first_pred_close - current_price) / current_price) * 100
            change_total = ((last_pred_close - current_price) / current_price) * 100

            # Improved confidence calculation based on interval and duration
            def calculate_confidence(change_total, interval, duration):
                abs_change = abs(change_total)
                
                if interval == "1h":
                    # Hourly predictions: more sensitive thresholds
                    if duration <= 3:
                        # Short-term hourly (1-3 hours)
                        if abs_change < 2: return "High"
                        elif abs_change < 5: return "Medium"
                        else: return "Low"
                    else:
                        # Long-term hourly (4+ hours)
                        if abs_change < 5: return "High"
                        elif abs_change < 10: return "Medium"
                        else: return "Low"
                else:
                    # Daily predictions: standard thresholds
                    if duration <= 5:
                        # Short-term daily (1-5 days)
                        if abs_change < 8: return "High"
                        elif abs_change < 15: return "Medium"
                        else: return "Low"
                    else:
                        # Long-term daily (6+ days)
                        if abs_change < 12: return "High"
                        elif abs_change < 20: return "Medium"
                        else: return "Low"

            confidence_level = calculate_confidence(change_total, interval, duration)

            result = {
                'success': True,
                'symbol': symbol,
                'interval': interval,
                'duration': duration,
                'current_price': current_price,
                'historical_data': historical_data,
                'predictions': predictions_list,
                'analysis': {
                    'next_period_change': round(change_1, 2),
                    'total_period_change': round(change_total, 2),
                    'prediction_confidence': confidence_level
                },
                'generated_at': datetime.now().isoformat()
            }

            logger.info(f"Successfully generated predictions for {symbol}")
            return result

        except Exception as e:
            logger.error(f"Error in predict_crypto_prices: {str(e)}")
            return {"error": f"Prediction failed: {str(e)}"}

# Initialize service instance
ml_service = MLPredictionService()