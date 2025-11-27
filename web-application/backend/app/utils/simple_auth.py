import hashlib
import uuid
import json
import os
import time
from functools import wraps
from flask import request, jsonify, session
from app.models.user import User

# Session file path
SESSION_FILE = os.path.join(os.path.dirname(__file__), '..', '..', 'sessions.json')

# Session settings
SESSION_TIMEOUT = 24 * 60 * 60  # 24 hours in seconds
SINGLE_SESSION_PER_USER = False  # Set to True to allow only one session per user

def load_sessions():
    """Load sessions from file"""
    try:
        if os.path.exists(SESSION_FILE):
            with open(SESSION_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading sessions: {e}")
    return {}

def save_sessions(sessions):
    """Save sessions to file"""
    try:
        with open(SESSION_FILE, 'w') as f:
            json.dump(sessions, f)
    except Exception as e:
        print(f"Error saving sessions: {e}")

def clean_expired_sessions():
    """Remove expired sessions"""
    current_time = time.time()
    expired_sessions = []
    
    for token, session_data in active_sessions.items():
        session_time = session_data.get('created_at_timestamp', 0)
        if current_time - session_time > SESSION_TIMEOUT:
            expired_sessions.append(token)
    
    for token in expired_sessions:
        del active_sessions[token]
    
    if expired_sessions:
        save_sessions(active_sessions)
        print(f"🧹 Cleaned up {len(expired_sessions)} expired sessions")
    
    return len(expired_sessions)

def clean_user_sessions(user_id):
    """Remove all existing sessions for a user (for single session mode)"""
    user_sessions = []
    
    for token, session_data in active_sessions.items():
        if session_data.get('user_id') == user_id:
            user_sessions.append(token)
    
    for token in user_sessions:
        del active_sessions[token]
    
    if user_sessions:
        print(f"🔄 Removed {len(user_sessions)} existing sessions for user {user_id}")
    
    return len(user_sessions)

# Load existing sessions on startup
active_sessions = load_sessions()

# Clean expired sessions on startup
expired_count = clean_expired_sessions()
if expired_count > 0:
    print(f"🧹 Startup cleanup: Removed {expired_count} expired sessions")

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    """Verify password against hash"""
    return hashlib.sha256(password.encode()).hexdigest() == hashed

def create_session(user_id):
    """Create a simple session for user"""
    # Clean expired sessions first
    clean_expired_sessions()
    
    # If single session mode, remove existing sessions for this user
    if SINGLE_SESSION_PER_USER:
        clean_user_sessions(user_id)
    
    session_token = str(uuid.uuid4())
    current_time = time.time()
    active_sessions[session_token] = {
        'user_id': user_id,
        'created_at': str(hash(str(user_id))),  # Simple timestamp alternative
        'created_at_timestamp': current_time  # Actual timestamp for expiration
    }
    # Save sessions to file
    save_sessions(active_sessions)
    return session_token

def get_user_from_session(session_token):
    """Get user from session token"""
    if session_token in active_sessions:
        # Check if session is expired
        session_data = active_sessions[session_token]
        session_time = session_data.get('created_at_timestamp', 0)
        current_time = time.time()
        
        if current_time - session_time > SESSION_TIMEOUT:
            # Session expired, remove it
            del active_sessions[session_token]
            save_sessions(active_sessions)
            print(f"🕐 Session expired and removed: {session_token[:8]}...")
            return None
            
        user_id = session_data['user_id']
        return User.find_by_id(user_id)
    return None

def destroy_session(session_token):
    """Destroy session"""
    if session_token in active_sessions:
        del active_sessions[session_token]
        # Save sessions to file
        save_sessions(active_sessions)

def simple_auth_required(f):
    """Decorator to require simple authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        # Get user from session
        current_user = get_user_from_session(token)
        if not current_user:
            return jsonify({'error': 'Token is invalid or expired'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated