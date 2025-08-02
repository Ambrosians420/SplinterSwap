"""
Authentication module for Splinterlands Trade API
Handles JWT token validation and user sessions
"""

import jwt
import requests
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, session
import logging

logger = logging.getLogger(__name__)

# Configuration
SPLINTERLANDS_API = "https://api.splinterlands.io"
AUTH_API = f"{SPLINTERLANDS_API}/auth/login"

def validate_splinterlands_token(username, token):
    """
    Validate Splinterlands JWT token
    """
    try:
        # Verify token with Splinterlands API
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        # Make request to Splinterlands API to validate token
        response = requests.get(
            f"{SPLINTERLANDS_API}/players/details?name={username}",
            headers=headers
        )
        
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, "Invalid token"
            
    except Exception as e:
        logger.error(f"Token validation error: {e}")
        return False, "Token validation failed"

def login_user(username, password):
    """
    Login user with Splinterlands credentials
    Returns JWT token if successful
    """
    try:
        login_data = {
            "name": username,
            "password": password
        }
        
        response = requests.post(AUTH_API, json=login_data)
        
        if response.status_code == 200:
            data = response.json()
            if 'token' in data:
                # Store token in session
                session['jwt_token'] = data['token']
                session['username'] = username
                session['login_time'] = datetime.now().isoformat()
                
                logger.info(f"User {username} logged in successfully")
                return True, data['token']
            else:
                return False, "No token received"
        else:
            return False, "Invalid credentials"
            
    except Exception as e:
        logger.error(f"Login error: {e}")
        return False, "Login failed"

def logout_user():
    """
    Logout current user
    """
    session.clear()
    logger.info("User logged out")

def require_auth(f):
    """
    Decorator to require authentication
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = session.get('jwt_token')
        username = session.get('username')
        
        if not token or not username:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Validate token
        is_valid, user_data = validate_splinterlands_token(username, token)
        
        if not is_valid:
            # Clear invalid session
            session.clear()
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Add user data to request context
        request.user_data = user_data
        request.username = username
        
        return f(*args, **kwargs)
    
    return decorated_function

def get_current_user():
    """
    Get current authenticated user information
    """
    return {
        'username': session.get('username'),
        'login_time': session.get('login_time'),
        'user_data': getattr(request, 'user_data', None)
    }

def is_authenticated():
    """
    Check if user is authenticated
    """
    token = session.get('jwt_token')
    username = session.get('username')
    
    if not token or not username:
        return False
    
    is_valid, _ = validate_splinterlands_token(username, token)
    return is_valid

# Flask routes for authentication
def init_auth_routes(app):
    """
    Initialize authentication routes
    """
    
    @app.route('/login', methods=['POST'])
    def login():
        """
        Login endpoint
        """
        try:
            data = request.json
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            username = data.get('username')
            password = data.get('password')
            
            if not username or not password:
                return jsonify({'error': 'Username and password required'}), 400
            
            success, message = login_user(username, password)
            
            if success:
                return jsonify({
                    'message': 'Login successful',
                    'username': username
                })
            else:
                return jsonify({'error': message}), 401
                
        except Exception as e:
            logger.error(f"Login route error: {e}")
            return jsonify({'error': 'Login failed'}), 500
    
    @app.route('/logout', methods=['POST'])
    def logout():
        """
        Logout endpoint
        """
        logout_user()
        return jsonify({'message': 'Logout successful'})
    
    @app.route('/me', methods=['GET'])
    @require_auth
    def get_user_info():
        """
        Get current user information
        """
        return jsonify(get_current_user())
    
    @app.route('/auth/status', methods=['GET'])
    def auth_status():
        """
        Check authentication status
        """
        return jsonify({
            'authenticated': is_authenticated(),
            'user': get_current_user() if is_authenticated() else None
        }) 