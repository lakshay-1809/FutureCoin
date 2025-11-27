import requests
import time
import pandas as pd
import numpy as np
from datetime import timedelta, datetime
import tensorflow as tf
import joblib
import os
from dotenv import load_dotenv

def get_and_process_data(coin="BTC", step="1d",limit=30,usd_to_inr=88.70):
    symbol_map = {
        "BTC": "BTCUSDT", "ETH": "ETHUSDT", "SOL": "SOLUSDT", 
        "DOT": "DOTUSDT", "LINK": "LINKUSDT", "LTC": "LTCUSDT"
    }

    symbol = symbol_map.get(coin.upper(), "BTCUSDT")
    interval = step

    url = "https://api.binance.com/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }
    response = requests.get(url, params=params)
    kline = response.json()
    df = pd.DataFrame(kline, columns=[
        'Open_Time', 'Open', 'High', 'Low', 'Close', 'Volume',
        'Close_Time', 'Quote_Volume', 'Count', 'Taker_Buy_Volume',
        'Taker_Buy_Quote_Volume', 'Ignore'
    ])

    df['Date_UTC'] = pd.to_datetime(df['Open_Time'], unit='ms')
    # Step 2: Localize the UTC time and convert it to India Standard Time (IST)
    # 'Asia/Kolkata' is the standard timezone name for IST (UTC+5:30)
    df['Date_IST'] = df['Date_UTC'].dt.tz_localize('utc').dt.tz_convert('Asia/Kolkata')
    df['Date'] = df['Date_IST'].dt.strftime('%Y-%m-%d %H:%M:%S')

    df.drop(columns=['Volume','Date_IST','Open_Time','Date_UTC','Close_Time','Quote_Volume','Count','Taker_Buy_Volume','Taker_Buy_Quote_Volume','Ignore'], inplace=True)

    price_columns = ['Open', 'High', 'Low', 'Close']
    df[price_columns] = df[price_columns].astype(float) 
    df[['Open', 'High', 'Low', 'Close']] = df[['Open', 'High', 'Low', 'Close']] * usd_to_inr
    return df

def prepare_data_for_model(df, scaler, time_steps=30):
    df_copy = df.drop(columns=['Date'])
    scaled_data = scaler.transform(df_copy)
    # Get the last 'time_steps' data points for prediction
    last_sequence = scaled_data[-time_steps:]
    # print(f"✅ Prepared sequence shape: {last_sequence.shape}")
    # print(f"Using last {time_steps} data points for prediction")

    return last_sequence
def predict_future_price(model, last_sequence, scaler, timeframe=5):
    future_predictions = []
    current_sequence = last_sequence.copy()

    for _ in range(timeframe):
        next_pred = model.predict(current_sequence.reshape(1, current_sequence.shape[0], current_sequence.shape[1]))
        future_predictions.append(next_pred[0])
        current_sequence = np.vstack([current_sequence[1:], next_pred[0]])

    return scaler.inverse_transform(np.array(future_predictions))

def generate_future_dates(last_date, interval, timeframe):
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

def predict_real_world_prices(model, scaler, symbol, time_steps,interval,
                             limit=30, timeframe=5,usd_to_inr=88.31):
    """
    Complete pipeline: Fetch data → Process → Predict

    Parameters:
    model: Your trained LSTM model
    scaler: Fitted scaler from training
    symbol: Cryptocurrency symbol
    interval: Time interval
    limit: How much historical data to fetch
    timeframe: How many future periods to predict

    Returns:
    Dictionary with predictions and metadata
    """

    print("🚀 STARTING REAL-WORLD PREDICTION PIPELINE")

    processed_df = get_and_process_data(symbol,interval,limit,usd_to_inr)
    if processed_df is None:
        return None

    last_sequence = prepare_data_for_model(processed_df, scaler,time_steps)
    if last_sequence is None:
        return None

    print(f"🔮 Predicting next {timeframe} {interval} periods...")

    future_predictions = predict_future_price(model, last_sequence, scaler, timeframe)

    results = {
        'symbol': symbol,
        'interval': interval,
        # 'last_actual_data': processed_df.tail(5),  # Last 5 actual data points
        'predictions': future_predictions,
        'prediction_dates': generate_future_dates(
            processed_df['Date'].iloc[-1], interval, timeframe
        ),
        'current_price': processed_df['Close'].iloc[-1],
        'fetch_time': datetime.now()
    }

    return results

def display_prediction_results(results):
    if results is None:
        print("❌ No results to display")
        return

    print("\n🎯 PREDICTION RESULTS")
    print("=" * 50)

    print(f"Symbol: {results['symbol']}")
    print(f"Interval: {results['interval']}")
    print(f"Current Price: ₹{results['current_price']:.2f}")
    print(f"Prediction Time: {results['fetch_time'].strftime('%Y-%m-%d %H:00')}")
    print()

    print("📈 FUTURE PREDICTIONS:")
    print("-" * 40)
    print(f"{'Period':<8} {'Date':<20} {'Open':<10} {'High':<10} {'Low':<10} {'Close':<10}")
    print("-" * 60)

    predictions = results['predictions']
    dates = results['prediction_dates']

    for i, (date, pred) in enumerate(zip(dates, predictions), 1):
        print(f"{i:<8} {date.strftime('%Y-%m-%d %H:00'):<20} "
              f"₹{pred[0]:<9.2f} ₹{pred[1]:<9.2f} ₹{pred[2]:<9.2f} ₹{pred[3]:<9.2f}")

    print()

    # Calculate price change predictions
    current_price = results['current_price']
    first_pred_close = predictions[0][3]  # First predicted close
    last_pred_close = predictions[-1][3]  # Last predicted close

    change_1 = ((first_pred_close - current_price) / current_price) * 100
    change_total = ((last_pred_close - current_price) / current_price) * 100

    print("📊 PRICE CHANGE ANALYSIS:")
    print("-" * 30)
    print(f"Next period change: {change_1:+.2f}%")
    print(f"Total period change: {change_total:+.2f}%")

def run_model(model, scaler,usd_to_inr,SYMBOL,INTERVAL,PREDICTION_TIME):

    print("🎉 CRYPTOCURRENCY PREDICTION")
    print("=" * 50)
    print()

    LIMIT = 40
    if(INTERVAL=="1h"):
        time_steps = 10
    else:
        time_steps = 30

    results = predict_real_world_prices(
        model=model,
        scaler=scaler,
        symbol=SYMBOL,
        time_steps=time_steps,
        interval=INTERVAL,
        limit=LIMIT,
        timeframe=PREDICTION_TIME,
        usd_to_inr=usd_to_inr
    )

    display_prediction_results(results)

    return results

if __name__ == "__main__":

    dotenv_path = os.path.join(os.path.dirname(__file__), '..', 'data-collection', '.env')
    load_dotenv(dotenv_path=dotenv_path)
    usd_to_inr = float(os.getenv("USD_TO_INR"))

    INTERVAL = "1d"
    SYMBOL = "BTC"
    PREDICTION_TIME = 5
    if INTERVAL == "1h":
        model_path = os.path.join(os.path.dirname(__file__), 'hourly_data_model', f'{SYMBOL}_hourly_model.keras')
        scaler_path = os.path.join(os.path.dirname(__file__), 'hourly_data_model', f'{SYMBOL}_hourly_scaler.pkl')

    else:
        model_path = os.path.join(os.path.dirname(__file__), 'daily_data_model', f'{SYMBOL}_daily_model.keras')
        scaler_path = os.path.join(os.path.dirname(__file__), 'daily_data_model', f'{SYMBOL}_daily_scaler.pkl')

    loaded_model = tf.keras.models.load_model(model_path)
    loaded_scaler = joblib.load(scaler_path)

    result = run_model(loaded_model,loaded_scaler,usd_to_inr,SYMBOL,INTERVAL,PREDICTION_TIME)