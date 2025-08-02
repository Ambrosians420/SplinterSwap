#!/usr/bin/env python3
"""
Deployment script for Splinterlands Trade API
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("Checking dependencies...")
    
    required_packages = [
        'flask',
        'beem',
        'requests',
        'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"✗ {package} - MISSING")
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Install them with: pip install -r requirements.txt")
        return False
    
    print("All dependencies are installed!")
    return True

def setup_environment():
    """Setup environment variables"""
    print("\nSetting up environment...")
    
    env_file = Path('.env')
    if not env_file.exists():
        print("Creating .env file...")
        env_content = """# Flask Configuration
SECRET_KEY=your-super-secret-key-change-this-in-production

# Hive Configuration
ADMIN_WALLET=splintermarket_admin
FEE_AMOUNT=100
HIVE_NODE=https://api.hive.blog

# Splinterlands API Configuration
SPLINTERLANDS_API=https://api.splinterlands.io
MARKET_API=https://api.splinterlands.io/market
AUTH_API=https://api.splinterlands.io/auth/login

# Database Configuration
DATABASE_PATH=trades.db

# Logging Configuration
LOG_LEVEL=INFO
"""
        env_file.write_text(env_content)
        print("✓ .env file created")
    else:
        print("✓ .env file already exists")

def init_database():
    """Initialize the database"""
    print("\nInitializing database...")
    
    try:
        import sqlite3
        conn = sqlite3.connect('trades.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS trades (
                     trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
                     proposer TEXT NOT NULL,
                     receiver TEXT NOT NULL,
                     proposer_assets TEXT NOT NULL,
                     receiver_assets TEXT NOT NULL,
                     proposer_value REAL DEFAULT 0,
                     receiver_value REAL DEFAULT 0,
                     status TEXT DEFAULT 'pending',
                     last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                     completed_at TIMESTAMP,
                     transaction_id TEXT,
                     proposer_confirmed BOOLEAN DEFAULT FALSE,
                     receiver_confirmed BOOLEAN DEFAULT FALSE,
                     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        conn.commit()
        conn.close()
        print("✓ Database initialized")
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return False
    
    return True

def run_tests():
    """Run basic tests"""
    print("\nRunning tests...")
    
    try:
        result = subprocess.run([sys.executable, 'test_api.py'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ Tests passed")
            return True
        else:
            print("✗ Tests failed")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"✗ Test execution failed: {e}")
        return False

def start_application():
    """Start the Flask application"""
    print("\nStarting application...")
    
    try:
        # Set environment variables
        os.environ['FLASK_ENV'] = 'development'
        
        # Import and run the app
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nApplication stopped by user")
    except Exception as e:
        print(f"✗ Failed to start application: {e}")
        return False
    
    return True

def main():
    """Main deployment function"""
    print("=== Splinterlands Trade API Deployment ===")
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Setup environment
    setup_environment()
    
    # Initialize database
    if not init_database():
        sys.exit(1)
    
    # Run tests
    if not run_tests():
        print("Warning: Tests failed, but continuing...")
    
    # Start application
    print("\nStarting the application...")
    print("The API will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the application")
    
    start_application()

if __name__ == "__main__":
    main() 