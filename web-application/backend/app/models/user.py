import hashlib
import datetime
from config.database import get_db_connection

class User:
    """User model for handling user operations"""
    
    def __init__(self, id=None, name=None, email=None, password_hash=None, created_at=None, last_login=None):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at
        self.last_login = last_login
    
    @staticmethod
    def hash_password(password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password, hashed):
        """Verify password against hash"""
        return hashlib.sha256(password.encode()).hexdigest() == hashed
    
    def save(self):
        """Save user to database"""
        connection = get_db_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            
            if self.id:
                # Update existing user
                cursor.execute('''
                    UPDATE users 
                    SET name = %s, email = %s, password_hash = %s, last_login = %s
                    WHERE id = %s
                ''', (self.name, self.email, self.password_hash, self.last_login, self.id))
            else:
                # Create new user
                cursor.execute('''
                    INSERT INTO users (name, email, password_hash, created_at)
                    VALUES (%s, %s, %s, %s)
                ''', (self.name, self.email, self.password_hash, datetime.datetime.utcnow()))
                self.id = cursor.lastrowid
            
            connection.commit()
            return True
            
        except Exception as e:
            print(f"Error saving user: {e}")
            return False
        finally:
            connection.close()
    
    @staticmethod
    def find_by_email(email):
        """Find user by email"""
        connection = get_db_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            result = cursor.fetchone()
            
            if result:
                return User(
                    id=result[0],
                    name=result[1],
                    email=result[2],
                    password_hash=result[3],
                    created_at=result[4],
                    last_login=result[5]
                )
            return None
            
        except Exception as e:
            print(f"Error finding user: {e}")
            return None
        finally:
            connection.close()
    
    @staticmethod
    def find_by_id(user_id):
        """Find user by ID"""
        connection = get_db_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
            result = cursor.fetchone()
            
            if result:
                return User(
                    id=result[0],
                    name=result[1],
                    email=result[2],
                    password_hash=result[3],
                    created_at=result[4],
                    last_login=result[5]
                )
            return None
            
        except Exception as e:
            print(f"Error finding user: {e}")
            return None
        finally:
            connection.close()
    
    def update_last_login(self):
        """Update user's last login timestamp"""
        self.last_login = datetime.datetime.utcnow()
        connection = get_db_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            cursor.execute(
                'UPDATE users SET last_login = %s WHERE id = %s',
                (self.last_login, self.id)
            )
            connection.commit()
            return True
            
        except Exception as e:
            print(f"Error updating last login: {e}")
            return False
        finally:
            connection.close()
    
    def to_dict(self):
        """Convert user to dictionary (excluding password)"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }