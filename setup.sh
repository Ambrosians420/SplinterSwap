#!/bin/bash

# Splinterlands Trade API Setup Script

echo "=== Splinterlands Trade API Setup ==="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed. Please install pip."
    exit 1
fi

echo "✓ pip3 found: $(pip3 --version)"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# Flask Configuration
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
EOF
    echo "✓ .env file created"
else
    echo "✓ .env file already exists"
fi

# Test the application
echo "Testing application..."
python3 -c "import app; print('✓ Application imports successfully')"

if [ $? -eq 0 ]; then
    echo ""
    echo "=== Setup Complete ==="
    echo ""
    echo "To run the application:"
    echo "1. Activate virtual environment: source venv/bin/activate"
    echo "2. Run the app: python app.py"
    echo ""
    echo "Or use the deployment script:"
    echo "python deploy.py"
    echo ""
    echo "For Docker deployment:"
    echo "docker-compose up --build"
    echo ""
else
    echo "✗ Setup failed. Please check the error messages above."
    exit 1
fi 