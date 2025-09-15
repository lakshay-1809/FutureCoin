import requests
from datetime import datetime
from dotenv import load_dotenv
import os
import json 
import csv
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

class CoinDeskHistoricalData:
    def __init__(self, api_key, usd_to_inr, *args, **kwargs):

        self.api_key = api_key
        self.usd_to_inr = usd_to_inr

        self.market = kwargs.get("market", "cadli")
        self.instrument = kwargs.get("instrument", "BTC-USD")
        self.interval = kwargs.get("interval", "days")
        self.aggregate = kwargs.get("aggregate", 1)
        self.limit = kwargs.get("limit", 60)

        self.url = f"https://data-api.coindesk.com/index/cc/v1/historical/{self.interval}"
        self.headers = {"Content-Type": "application/json; charset=utf-8"}

# change krna hai timestamp
        if self.instrument == "ETH-INR":
            self.min_timestamp = 1438905600  # Ethereum launch
        elif self.instrument == "BTC-INR":
            self.min_timestamp = 1286575200  # BTC permanently above ₹1 (2010-10-09)
        else:
            self.min_timestamp = 1388534400

    def fetch_all_data(self):
        all_data = []
        to_ts = int(datetime.now().timestamp())
        local_min_timestamp = self.min_timestamp

        while True:
            params = {
                "market": self.market,
                "instrument": self.instrument,
                "aggregate": self.aggregate,
                "limit": self.limit,
                "fill" : "true",
                "apply_mapping": "true",
                "response_format": "json",
                "to_ts": to_ts,
                "api_key": self.api_key
            }
            response = requests.get(self.url, params=params, headers=self.headers)
            if response.status_code != 200:
                try:
                    error_data = response.json()
                    if "Err" in error_data and "other_info" in error_data["Err"]:
                        suggested_min_ts = error_data["Err"]["other_info"].get("first")
                        if suggested_min_ts:
                            print(f"Adjusting min timestamp to {suggested_min_ts} for {self.instrument}")
                            local_min_timestamp = suggested_min_ts
                            to_ts = int(datetime.now().timestamp())
                            all_data.clear()
                            continue
                except Exception:
                    pass 

                raise Exception(f"API Error: {response.status_code} : {response.text}")

            data = response.json().get("Data", [])
            if not data:
                break   
            all_data.extend(data)
            print(f"  📊 Fetched {len(data)} hours, total: {len(all_data)} data points")

            oldest_timestamp = min(entry['TIMESTAMP'] for entry in data)
            if oldest_timestamp <= local_min_timestamp: 
                break
            to_ts = oldest_timestamp - 1
            time.sleep(1)

        return list(reversed(all_data))
    
    def format_timestamp(self, timestamp, unit):
        if unit == "MINUTE":
            return datetime.utcfromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M')
        elif unit == "HOUR":
            return datetime.utcfromtimestamp(timestamp).strftime('%Y-%m-%d %H:00')
        else:
            return datetime.utcfromtimestamp(timestamp).strftime('%Y-%m-%d')
        
    def save_to_csv(self, data, symbol):
        os.makedirs('data', exist_ok=True)
        # Different filename for hourly vs daily data
        if self.interval == "hours":
            filename = f"data/{symbol.replace('-', '_')}_hourly_data.csv"
        else:
            filename = f"data/{symbol.replace('-', '_')}_historical_data.csv"
            
        with open(filename, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            header = [
                "Date", "Open (INR)", "High (INR)", "Low (INR)", "Close (INR)", "Volume", 
                "Quote Volume (INR)", "Market", "Instrument", "Total Index Updates"
            ]
            writer.writerow(header)

            for entry in data:
                unit = entry.get('UNIT', self.interval.upper())
                timestamp = entry['TIMESTAMP']
                date_str = self.format_timestamp(timestamp, unit)

                open_inr = entry.get('OPEN', 0)
                high_inr = entry.get('HIGH', 0)
                low_inr = entry.get('LOW', 0)
                close_inr = entry.get('CLOSE', 0)
                quote_volume_inr = entry.get('QUOTE_VOLUME', 0)

                writer.writerow([
                    date_str,
                    open_inr,
                    high_inr,
                    low_inr,
                    close_inr,
                    entry.get('VOLUME', 0),
                    quote_volume_inr,
                    entry.get('MARKET'),
                    entry.get('INSTRUMENT'),
                    entry.get('TOTAL_INDEX_UPDATES', 0)
                ])
            
    @staticmethod
    def fetch_and_save(symbol, name, api_key, usd_to_inr):
        client = CoinDeskHistoricalData(
            api_key=api_key,
            usd_to_inr=1.0,    # No conversion needed since data is already in INR
            instrument=symbol,
            interval="days",   # Change to "hours" for hourly data
            aggregate=1,
            limit=1000
        )

        try:
            print(f"Fetching historical data for {name} ({symbol})...")
            data = client.fetch_all_data()
            if not data:
                print(f"⚠️ No data for {name} ({symbol})")
                return
            
            # Check if coin has EVER been below ₹1 in entire history
            # For BTC-INR, we already filtered by timestamp, so skip this check
            if symbol == "BTC-INR":
                # Bitcoin data is already filtered to start from when it permanently stayed above ₹1
                historical_lows_inr = [entry.get('LOW', 0) for entry in data]
                min_historical_low = min(historical_lows_inr) if historical_lows_inr else 0
                print(f"✅ Bitcoin data filtered from 2010-10-09 onwards (timestamp filtering)")
            else:
                historical_lows_inr = [entry.get('LOW', 0) for entry in data]
                min_historical_low = min(historical_lows_inr) if historical_lows_inr else 0
                
                if min_historical_low < 1:
                    print(f"🔴 Skipping {name} ({symbol}) - Historical minimum: ₹{min_historical_low:.6f} (has been under ₹1)")
                    return
            
            latest_close_inr = data[-1]['CLOSE']
            
            print(f"✅ {name} ({symbol}) - Current: ₹{latest_close_inr:,.2f} | Historical Min: ₹{min_historical_low:.2f} | Data points: {len(data)}")
            client.save_to_csv(data, symbol)
            
            if client.interval == "hours":  
                print(f"📁 Saved hourly data to data/{symbol.replace('-', '_')}_hourly_data.csv")
            else:
                print(f"📁 Saved daily data to data/{symbol.replace('-', '_')}_historical_data.csv")
        
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")

if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("COINDESK_API_KEY")
    usd_to_inr = float(os.getenv("USD_TO_INR"))

    with open("symbols.json", "r", encoding='utf-8') as f:
        symbols = json.load(f)

    print("🚀 Processing all cryptocurrencies in INR...")
    max_threads = 5

    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        futures = [
            executor.submit(
                CoinDeskHistoricalData.fetch_and_save,
                coin['symbol'],
                coin['name'],
                api_key,
                usd_to_inr
            ) for coin in symbols
        ]

        for future in as_completed(futures):
            pass
