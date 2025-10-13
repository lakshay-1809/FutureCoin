import pymysql
from flask import current_app

def get_db_config():
    """Get database configuration from Flask config"""
    return {
        'host': current_app.config['MYSQL_HOST'],
        'user': current_app.config['MYSQL_USER'],
        'password': current_app.config['MYSQL_PASSWORD'],
        'database': current_app.config['MYSQL_DATABASE'],
        'port': current_app.config['MYSQL_PORT'],
        'charset': 'utf8mb4'
    }

def init_database():
    """Initialize the MySQL database and create tables"""
    try:
        # First connect without specifying database to create it
        temp_config = get_db_config()
        database_name = temp_config.pop('database')
        
        connection = pymysql.connect(**temp_config)
        cursor = connection.cursor()
        
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
        cursor.execute(f"USE {database_name}")
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL
            )
        ''')
        
        connection.commit()
        connection.close()
        print("Database and tables created successfully!")
        return True
        
    except Exception as e:
        print(f"Database initialization error: {e}")
        return False

def get_db_connection():
    """Get a database connection"""
    try:
        return pymysql.connect(**get_db_config())
    except Exception as e:
        print(f"Database connection error: {e}")
        return None