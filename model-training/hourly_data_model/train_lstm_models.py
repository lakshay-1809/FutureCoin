#!/usr/bin/env python3
"""
LSTM Model Training Script for Cryptocurrency Price Prediction
This script trains LSTM models and saves them as .keras and .pkl files
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
TF_AVAILABLE = True
print("✅ TensorFlow imported successfully!")

class CryptoLSTMTrainer:
    def __init__(self, symbol='BTC', time_steps=30):
        """
        Initialize LSTM trainer for cryptocurrency
        
        Args:
            symbol (str): Cryptocurrency symbol
            time_steps (int): Number of time steps for LSTM
        """
        self.symbol = symbol
        self.time_steps = time_steps
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.data = None
        
    def load_data(self, file_path):
        """Load cryptocurrency data"""
        try:
            self.data = pd.read_csv(file_path)
            print(f"✅ Loaded {len(self.data)} records for {self.symbol}")
            return True
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def preprocess_data(self):
        """Preprocess data for LSTM training"""
        print("🔧 Preprocessing data...")
        
        # Convert Date to datetime and sort
        self.data['Date'] = pd.to_datetime(self.data['Date'])
        self.data = self.data.sort_values('Date').reset_index(drop=True)
        
        # Remove rows with zero volume
        initial_count = len(self.data)
        self.data = self.data[self.data['Volume'] > 0].reset_index(drop=True)
        print(f"📉 Removed {initial_count - len(self.data)} zero-volume records")
        
        # Select features for training (OHLC)
        features = ['Open (INR)', 'High (INR)', 'Low (INR)', 'Close (INR)']
        self.feature_data = self.data[features].values.astype(float)
        
        # Scale the data
        self.scaled_data = self.scaler.fit_transform(self.feature_data)
        
        print(f"✅ Data preprocessed: {len(self.scaled_data)} samples, {len(features)} features")
        return True
    
    def create_sequences(self):
        """Create sequences for LSTM training"""
        print(f"🔄 Creating sequences with {self.time_steps} time steps...")
        
        X, y = [], []
        for i in range(self.time_steps, len(self.scaled_data)):
            X.append(self.scaled_data[i-self.time_steps:i])
            y.append(self.scaled_data[i])
        
        X, y = np.array(X), np.array(y)
        
        # Split data (80% train, 20% test)
        split_idx = int(len(X) * 0.8)
        
        self.X_train = X[:split_idx]
        self.X_test = X[split_idx:]
        self.y_train = y[:split_idx]
        self.y_test = y[split_idx:]
        
        print(f"📚 Training sequences: {self.X_train.shape}")
        print(f"🧪 Testing sequences: {self.X_test.shape}")
        
        return True
    
    def build_lstm_model(self):
        """Build LSTM model architecture"""
        if not TF_AVAILABLE:
            print("❌ TensorFlow not available. Cannot build LSTM model.")
            return False
            
        print("🏗️ Building LSTM model...")
        
        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=(self.time_steps, 4)),
            Dropout(0.2),
            
            LSTM(50, return_sequences=True),
            Dropout(0.2),
            
            LSTM(50),
            Dropout(0.2),
            
            Dense(4)  # Output: Open, High, Low, Close
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        self.model = model
        print("✅ LSTM model built successfully!")
        model.summary()
        
        return True
    
    def train_model(self, epochs=50, batch_size=32):
        """Train the LSTM model"""
        if not TF_AVAILABLE or self.model is None:
            print("❌ Cannot train: TensorFlow not available or model not built")
            return False
            
        print(f"🚀 Training model for {epochs} epochs...")
        
        # Add early stopping
        early_stopping = tf.keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        )
        
        # Train the model
        history = self.model.fit(
            self.X_train, self.y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_data=(self.X_test, self.y_test),
            callbacks=[early_stopping],
            verbose=1
        )
        
        print("✅ Model training completed!")
        
        # Plot training history
        self.plot_training_history(history)
        
        return True
    
    def plot_training_history(self, history):
        """Plot training history"""
        plt.figure(figsize=(12, 4))
        
        plt.subplot(1, 2, 1)
        plt.plot(history.history['loss'], label='Training Loss')
        plt.plot(history.history['val_loss'], label='Validation Loss')
        plt.title('Model Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.legend()
        plt.grid(True)
        
        plt.subplot(1, 2, 2)
        plt.plot(history.history['mae'], label='Training MAE')
        plt.plot(history.history['val_mae'], label='Validation MAE')
        plt.title('Model MAE')
        plt.xlabel('Epoch')
        plt.ylabel('MAE')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig(f'{self.symbol}_training_history.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def evaluate_model(self):
        """Evaluate model performance"""
        if not TF_AVAILABLE or self.model is None:
            print("❌ Cannot evaluate: Model not available")
            return None
            
        print("📊 Evaluating model performance...")
        
        # Make predictions
        train_pred = self.model.predict(self.X_train)
        test_pred = self.model.predict(self.X_test)
        
        # Inverse transform predictions
        train_pred_inv = self.scaler.inverse_transform(train_pred)
        test_pred_inv = self.scaler.inverse_transform(test_pred)
        y_train_inv = self.scaler.inverse_transform(self.y_train)
        y_test_inv = self.scaler.inverse_transform(self.y_test)
        
        # Calculate metrics for Close price (index 3)
        train_rmse = np.sqrt(mean_squared_error(y_train_inv[:, 3], train_pred_inv[:, 3]))
        test_rmse = np.sqrt(mean_squared_error(y_test_inv[:, 3], test_pred_inv[:, 3]))
        
        train_mae = mean_absolute_error(y_train_inv[:, 3], train_pred_inv[:, 3])
        test_mae = mean_absolute_error(y_test_inv[:, 3], test_pred_inv[:, 3])
        
        train_r2 = r2_score(y_train_inv[:, 3], train_pred_inv[:, 3])
        test_r2 = r2_score(y_test_inv[:, 3], test_pred_inv[:, 3])
        
        print(f"\n📈 {self.symbol} MODEL PERFORMANCE")
        print("=" * 50)
        print("TRAINING SET:")
        print(f"  RMSE: ₹{train_rmse:,.2f}")
        print(f"  MAE:  ₹{train_mae:,.2f}")
        print(f"  R²:   {train_r2:.4f}")
        
        print("\nTEST SET:")
        print(f"  RMSE: ₹{test_rmse:,.2f}")
        print(f"  MAE:  ₹{test_mae:,.2f}")
        print(f"  R²:   {test_r2:.4f}")
        
        # Plot predictions
        self.plot_predictions(y_test_inv[:, 3], test_pred_inv[:, 3])
        
        return {
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'train_mae': train_mae,
            'test_mae': test_mae,
            'train_r2': train_r2,
            'test_r2': test_r2
        }
    
    def plot_predictions(self, actual, predicted, n_points=200):
        """Plot actual vs predicted prices"""
        plt.figure(figsize=(15, 6))
        
        # Plot last n_points for better visualization
        actual_plot = actual[-n_points:]
        pred_plot = predicted[-n_points:]
        
        plt.plot(actual_plot, label='Actual', alpha=0.8)
        plt.plot(pred_plot, label='Predicted', alpha=0.8)
        plt.title(f'{self.symbol} Price Prediction (Last {n_points} hours)')
        plt.xlabel('Time')
        plt.ylabel('Price (INR)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{self.symbol}_predictions.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def save_model(self, hourly=True):
        """Save the trained model and scaler"""
        if not TF_AVAILABLE or self.model is None:
            print("❌ Cannot save: Model not available")
            return False
            
        # Create directories
        if hourly:
            model_dir = "model-training/hourly_data_model"
            model_file = f"{self.symbol}_hourly_model.keras"
            scaler_file = f"{self.symbol}_hourly_scaler.pkl"
        else:
            model_dir = "model-training/daily_data_model"
            model_file = f"{self.symbol}_daily_model.keras"
            scaler_file = f"{self.symbol}_daily_scaler.pkl"
        
        os.makedirs(model_dir, exist_ok=True)
        
        # Save model and scaler
        model_path = os.path.join(model_dir, model_file)
        scaler_path = os.path.join(model_dir, scaler_file)
        
        self.model.save(model_path)
        joblib.dump(self.scaler, scaler_path)
        
        print(f"✅ Model saved: {model_path}")
        print(f"✅ Scaler saved: {scaler_path}")
        
        return True

def create_alternative_model_files():
    """Create dummy model files if TensorFlow is not available"""
    print("🔧 Creating alternative model structure...")
    
    symbols = ['BTC', 'ETH', 'SOL', 'DOT', 'LINK', 'LTC']
    
    for symbol in symbols:
        # Create directories
        hourly_dir = "model-training/hourly_data_model"
        daily_dir = "model-training/daily_data_model"
        os.makedirs(hourly_dir, exist_ok=True)
        os.makedirs(daily_dir, exist_ok=True)
        
        # Create placeholder scaler
        scaler = MinMaxScaler(feature_range=(0, 1))
        # Fit with dummy data
        dummy_data = np.random.rand(100, 4) * 1000
        scaler.fit(dummy_data)
        
        # Save scaler files
        joblib.dump(scaler, os.path.join(hourly_dir, f"{symbol}_hourly_scaler.pkl"))
        joblib.dump(scaler, os.path.join(daily_dir, f"{symbol}_daily_scaler.pkl"))
        
        print(f"✅ Created scaler files for {symbol}")
        
        # Create placeholder model info
        model_info = {
            'symbol': symbol,
            'time_steps': 30,
            'features': ['Open (INR)', 'High (INR)', 'Low (INR)', 'Close (INR)'],
            'note': 'Placeholder - Train with TensorFlow for actual model'
        }
        
        # Save model info
        with open(os.path.join(hourly_dir, f"{symbol}_hourly_model_info.txt"), 'w') as f:
            f.write(str(model_info))
        with open(os.path.join(daily_dir, f"{symbol}_daily_model_info.txt"), 'w') as f:
            f.write(str(model_info))

def train_crypto_model(symbol='BTC', data_path=None):
    """Train LSTM model for a specific cryptocurrency"""
    print(f"\n🚀 TRAINING LSTM MODEL FOR {symbol}")
    print("=" * 60)
    
    if not TF_AVAILABLE:
        print("❌ TensorFlow not available. Creating alternative files...")
        create_alternative_model_files()
        return False
    
    # Set data path
    if data_path is None:
        data_path = f"../data-collection/data/{symbol}_INR_hourly_data.csv"
    
    # Initialize trainer
    trainer = CryptoLSTMTrainer(symbol=symbol, time_steps=30)
    
    # Load and preprocess data
    if not trainer.load_data(data_path):
        return False
    
    if not trainer.preprocess_data():
        return False
    
    if not trainer.create_sequences():
        return False
    
    # Build and train model
    if not trainer.build_lstm_model():
        return False
    
    if not trainer.train_model(epochs=50, batch_size=32):
        return False
    
    # Evaluate model
    metrics = trainer.evaluate_model()
    
    # Save model
    trainer.save_model(hourly=True)
    
    print(f"✅ {symbol} model training completed!")
    return True

def main():
    """Main training function"""
    print("🪙 CRYPTOCURRENCY LSTM MODEL TRAINER")
    print("=" * 60)
    
    if not TF_AVAILABLE:
        print("⚠️ TensorFlow not available.")
        print("Creating placeholder files for development...")
        create_alternative_model_files()
        print("\n📝 To get actual trained models:")
        print("1. Fix TensorFlow installation")
        print("2. Run this script again")
        return
    
    # Train models for available cryptocurrencies
    symbols = ['BTC', 'ETH', 'SOL', 'DOT', 'LINK', 'LTC']
    successful_trainings = []
    
    for symbol in symbols:
        data_path = f"../data-collection/data/{symbol}_INR_hourly_data.csv"
        
        # Check if data file exists
        if not os.path.exists(data_path):
            print(f"⏭️ Skipping {symbol}: Data file not found")
            continue
        
        # Train model
        if train_crypto_model(symbol, data_path):
            successful_trainings.append(symbol)
        else:
            print(f"❌ Failed to train model for {symbol}")
    
    # Summary
    print(f"\n🎉 TRAINING SUMMARY")
    print("=" * 50)
    print(f"Successfully trained: {', '.join(successful_trainings)}")
    print(f"Total models: {len(successful_trainings)}")
    
    if successful_trainings:
        print(f"\n✅ Model files created in model-training/hourly_data_model/")
        print("You can now run model.py for predictions!")
    else:
        print("❌ No models were successfully trained.")

if __name__ == "__main__":
    main()