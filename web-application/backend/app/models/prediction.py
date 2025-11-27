from datetime import datetime
from config.database import get_db_connection
import uuid
import pymysql.cursors

class Prediction:
    def __init__(self, id=None, user_id=None, timestamp=None, symbol=None, 
                 period=None, duration=None, current_price=None, predicted_price=None,
                 actual_change=None, predicted_change=None, confidence=None,
                 accuracy=None, status='pending', created_at=None):
        self.id = id or str(uuid.uuid4())
        self.user_id = user_id
        self.timestamp = timestamp
        self.symbol = symbol
        self.period = period
        self.duration = duration
        self.current_price = current_price
        self.predicted_price = predicted_price
        self.actual_change = actual_change
        self.predicted_change = predicted_change
        self.confidence = confidence
        self.accuracy = accuracy
        self.status = status
        self.created_at = created_at

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'timestamp': self.timestamp.isoformat() if isinstance(self.timestamp, datetime) else self.timestamp,
            'symbol': self.symbol,
            'period': self.period,
            'duration': self.duration,
            'currentPrice': float(self.current_price) if self.current_price else None,
            'predictedPrice': float(self.predicted_price) if self.predicted_price else None,
            'actualChange': float(self.actual_change) if self.actual_change else None,
            'predictedChange': float(self.predicted_change) if self.predicted_change else None,
            'confidence': self.confidence,
            'accuracy': float(self.accuracy) if self.accuracy else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at
        }

    @classmethod
    def create_table(cls):
        """Create the predictions table if it doesn't exist"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        create_table_query = """
        CREATE TABLE IF NOT EXISTS predictions (
            id VARCHAR(255) PRIMARY KEY,
            user_id INT NOT NULL,
            timestamp DATETIME NOT NULL,
            symbol VARCHAR(10) NOT NULL,
            period VARCHAR(10) NOT NULL,
            duration INT NOT NULL,
            current_price DECIMAL(15,2) NOT NULL,
            predicted_price DECIMAL(15,2) NOT NULL,
            actual_change DECIMAL(8,4) DEFAULT NULL,
            predicted_change DECIMAL(8,4) NOT NULL,
            confidence VARCHAR(10) NOT NULL,
            accuracy DECIMAL(5,2) DEFAULT NULL,
            status ENUM('pending', 'completed', 'expired') DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_user_id (user_id),
            INDEX idx_symbol (symbol),
            INDEX idx_timestamp (timestamp),
            INDEX idx_status (status)
        )
        """
        
        cursor.execute(create_table_query)
        connection.commit()
        cursor.close()
        connection.close()

    def save(self):
        """Save prediction to database"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        insert_query = """
        INSERT INTO predictions (
            id, user_id, timestamp, symbol, period, duration,
            current_price, predicted_price, actual_change, predicted_change,
            confidence, accuracy, status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(insert_query, (
            self.id, self.user_id, self.timestamp, self.symbol, self.period,
            self.duration, self.current_price, self.predicted_price,
            self.actual_change, self.predicted_change, self.confidence,
            self.accuracy, self.status
        ))
        
        connection.commit()
        cursor.close()
        connection.close()
        return self

    @classmethod
    def get_by_user_id(cls, user_id, limit=None, offset=None):
        """Get all predictions for a specific user"""
        try:
            connection = get_db_connection()
            if not connection:
                print("❌ Failed to get database connection")
                return []
                
            cursor = connection.cursor(pymysql.cursors.DictCursor)
            
            query = """
            SELECT * FROM predictions 
            WHERE user_id = %s 
            ORDER BY created_at DESC
            """
            
            if limit:
                query += f" LIMIT {limit}"
            if offset:
                query += f" OFFSET {offset}"
                
            cursor.execute(query, (user_id,))
            results = cursor.fetchall()
            
            predictions = []
            for row in results:
                prediction = cls(
                    id=row['id'],
                    user_id=row['user_id'],
                    timestamp=row['timestamp'],
                    symbol=row['symbol'],
                    period=row['period'],
                    duration=row['duration'],
                    current_price=row['current_price'],
                    predicted_price=row['predicted_price'],
                    actual_change=row['actual_change'],
                    predicted_change=row['predicted_change'],
                    confidence=row['confidence'],
                    accuracy=row['accuracy'],
                    status=row['status'],
                    created_at=row['created_at']
                )
                predictions.append(prediction)
            
            cursor.close()
            connection.close()
            return predictions
            
        except Exception as e:
            print(f"❌ Error in get_by_user_id: {str(e)}")
            import traceback
            print(f"❌ Traceback: {traceback.format_exc()}")
            return []

    @classmethod
    def get_by_id(cls, prediction_id, user_id):
        """Get a specific prediction by ID for a user"""
        connection = get_db_connection()
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        
        query = "SELECT * FROM predictions WHERE id = %s AND user_id = %s"
        cursor.execute(query, (prediction_id, user_id))
        result = cursor.fetchone()
        
        if result:
            prediction = cls(
                id=result['id'],
                user_id=result['user_id'],
                timestamp=result['timestamp'],
                symbol=result['symbol'],
                period=result['period'],
                duration=result['duration'],
                current_price=result['current_price'],
                predicted_price=result['predicted_price'],
                actual_change=result['actual_change'],
                predicted_change=result['predicted_change'],
                confidence=result['confidence'],
                accuracy=result['accuracy'],
                status=result['status'],
                created_at=result['created_at']
            )
            cursor.close()
            connection.close()
            return prediction
        
        cursor.close()
        connection.close()
        return None

    def update(self):
        """Update prediction in database"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        update_query = """
        UPDATE predictions SET
            actual_change = %s,
            accuracy = %s,
            status = %s
        WHERE id = %s AND user_id = %s
        """
        
        cursor.execute(update_query, (
            self.actual_change, self.accuracy, self.status, self.id, self.user_id
        ))
        
        connection.commit()
        cursor.close()
        connection.close()
        return self

    @classmethod
    def delete_by_id(cls, prediction_id, user_id):
        """Delete a prediction by ID for a user"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        delete_query = "DELETE FROM predictions WHERE id = %s AND user_id = %s"
        cursor.execute(delete_query, (prediction_id, user_id))
        
        rows_affected = cursor.rowcount
        connection.commit()
        cursor.close()
        connection.close()
        
        return rows_affected > 0

    @classmethod
    def delete_all_by_user_id(cls, user_id):
        """Delete all predictions for a user"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        delete_query = "DELETE FROM predictions WHERE user_id = %s"
        cursor.execute(delete_query, (user_id,))
        
        rows_affected = cursor.rowcount
        connection.commit()
        cursor.close()
        connection.close()
        
        return rows_affected

    @classmethod
    def get_user_stats(cls, user_id):
        """Get prediction statistics for a user"""
        connection = get_db_connection()
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        
        stats_query = """
        SELECT 
            COUNT(*) as total_predictions,
            COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_predictions,
            COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_predictions,
            AVG(CASE WHEN accuracy IS NOT NULL THEN accuracy END) as avg_accuracy,
            MAX(accuracy) as best_accuracy,
            MIN(accuracy) as worst_accuracy
        FROM predictions 
        WHERE user_id = %s
        """
        
        cursor.execute(stats_query, (user_id,))
        result = cursor.fetchone()
        
        cursor.close()
        connection.close()
        return result or {}