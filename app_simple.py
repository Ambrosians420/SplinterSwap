from beem import Hive
from beem.transactionbuilder import TransactionBuilder
from beem.exceptions import InsufficientAuthorityError, MissingKeyError
import json
import sqlite3
from flask import Flask, request, jsonify, session
from datetime import datetime, timedelta
import requests
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = "your-secret-key"

# Configuration
ADMIN_WALLET = "splintermarket_admin"
FEE_AMOUNT = 100
HIVE_NODE = "https://api.hive.blog"
SPLINTERLANDS_API = "https://api.splinterlands.io"
MARKET_API = "https://api.splinterlands.io/market"
AUTH_API = "https://api.splinterlands.io/auth/login"

def get_hive_client():
    """Get Hive client instance - this was missing in your original code"""
    return Hive(node=HIVE_NODE)

# Database setup with transaction_id column
def init_db():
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
    logger.info("Database initialized successfully")

def validate_trade_data(data):
    """Validate trade data - this was missing in your original code"""
    required_fields = ['proposer', 'receiver', 'proposer_assets', 'receiver_assets']
    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: {field}"
    
    if not isinstance(data['proposer_assets'], list) or not isinstance(data['receiver_assets'], list):
        return False, "Assets must be lists"
    
    return True, "Valid"

# Execute trade with transaction ID logging
def execute_trade(trade_id, proposer, receiver, proposer_assets, receiver_assets, proposer_key, receiver_key):
    try:
        logger.info(f"Executing trade {trade_id} between {proposer} and {receiver}")
        
        hive = get_hive_client()
        tx = TransactionBuilder()

        # Validate assets before processing
        if not proposer_assets or not receiver_assets:
            raise ValueError("Both proposer and receiver must have assets to trade")

        # Transfer proposer assets to receiver
        for asset in proposer_assets:
            tx.appendOps({
                "type": "custom_json",
                "id": "splinterlands_trade",
                "required_auths": [proposer],
                "required_posting_auths": [],
                "json": json.dumps({
                    "action": "transfer_asset",
                    "asset_id": asset,
                    "to": receiver,
                    "trade_id": trade_id
                })
            })

        # Transfer receiver assets to proposer
        for asset in receiver_assets:
            tx.appendOps({
                "type": "custom_json",
                "id": "splinterlands_trade",
                "required_auths": [receiver],
                "required_posting_auths": [],
                "json": json.dumps({
                    "action": "transfer_asset",
                    "asset_id": asset,
                    "to": proposer,
                    "trade_id": trade_id
                })
            })

        # Transfer DEC fees
        tx.appendOps({
            "type": "transfer",
            "from": proposer,
            "to": ADMIN_WALLET,
            "amount": f"{FEE_AMOUNT} DEC",
            "memo": f"Trade fee for trade_id {trade_id}"
        })
        tx.appendOps({
            "type": "transfer",
            "from": receiver,
            "to": ADMIN_WALLET,
            "amount": f"{FEE_AMOUNT} DEC",
            "memo": f"Trade fee for trade_id {trade_id}"
        })

        # Sign with both users' keys
        if proposer_key:
            tx.appendWif(proposer_key)
        if receiver_key:
            tx.appendWif(receiver_key)
        
        tx.sign()
        tx_id = tx.broadcast()

        # Log transaction ID
        conn = sqlite3.connect('trades.db')
        c = conn.cursor()
        c.execute('UPDATE trades SET transaction_id = ?, last_modified = ? WHERE trade_id = ?', 
                 (tx_id, datetime.now(), trade_id))
        conn.commit()
        conn.close()

        logger.info(f"Trade {trade_id} executed successfully with transaction ID: {tx_id}")
        return tx_id
        
    except InsufficientAuthorityError as e:
        logger.error(f"Insufficient authority for trade {trade_id}: {e}")
        raise Exception("Insufficient Resource Credits or invalid keys")
    except MissingKeyError as e:
        logger.error(f"Missing key for trade {trade_id}: {e}")
        raise Exception("Missing private key for signing")
    except ValueError as e:
        logger.error(f"Validation error for trade {trade_id}: {e}")
        raise
    except Exception as e:
        logger.error(f"Transaction failed for trade {trade_id}: {e}")
        raise Exception(f"Transaction failed: {str(e)}")

# Simple authentication check - this was missing proper implementation
def require_auth(f):
    """Simple authentication decorator"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = session.get('jwt_token')
        if not token:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

# Create trade endpoint - this was missing in your original code
@app.route('/create_trade', methods=['POST'])
@require_auth
def create_trade():
    """Create a new trade"""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Validate trade data
        is_valid, message = validate_trade_data(data)
        if not is_valid:
            return jsonify({'error': message}), 400

        # Store trade in database
        conn = sqlite3.connect('trades.db')
        c = conn.cursor()
        c.execute('''INSERT INTO trades 
                     (proposer, receiver, proposer_assets, receiver_assets, proposer_value, receiver_value, status)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                 (data['proposer'], data['receiver'], 
                  json.dumps(data['proposer_assets']), json.dumps(data['receiver_assets']),
                  data.get('proposer_value', 0), data.get('receiver_value', 0), 'pending'))
        
        trade_id = c.lastrowid
        conn.commit()
        conn.close()

        logger.info(f"Trade {trade_id} created between {data['proposer']} and {data['receiver']}")
        return jsonify({
            'trade_id': trade_id,
            'status': 'Trade created successfully',
            'message': 'Both parties need to confirm the trade'
        }), 201

    except Exception as e:
        logger.error(f"Error creating trade: {e}")
        return jsonify({'error': 'Failed to create trade'}), 500

# Get trade endpoint - this was missing in your original code
@app.route('/get_trade/<int:trade_id>', methods=['GET'])
@require_auth
def get_trade(trade_id):
    """Get trade details"""
    try:
        conn = sqlite3.connect('trades.db')
        c = conn.cursor()
        c.execute('SELECT * FROM trades WHERE trade_id = ?', (trade_id,))
        trade = c.fetchone()
        conn.close()

        if not trade:
            return jsonify({'error': 'Trade not found'}), 404

        # Convert to dictionary for JSON response
        columns = ['trade_id', 'proposer', 'receiver', 'proposer_assets', 'receiver_assets',
                   'proposer_value', 'receiver_value', 'status', 'last_modified', 'completed_at',
                   'transaction_id', 'proposer_confirmed', 'receiver_confirmed', 'created_at']
        
        trade_dict = dict(zip(columns, trade))
        trade_dict['proposer_assets'] = json.loads(trade_dict['proposer_assets'])
        trade_dict['receiver_assets'] = json.loads(trade_dict['receiver_assets'])
        
        return jsonify(trade_dict)
    except Exception as e:
        logger.error(f"Error getting trade {trade_id}: {e}")
        return jsonify({'error': 'Failed to get trade'}), 500

# Modified confirm_trade endpoint with improved error handling
@app.route('/confirm_trade/<int:trade_id>', methods=['POST'])
@require_auth
def confirm_trade(trade_id):
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        user = data.get('user')
        is_proposer = data.get('is_proposer', False)
        private_key = data.get('private_key')

        if not user or private_key is None:
            return jsonify({'error': 'Missing user or private key'}), 400

        conn = sqlite3.connect('trades.db')
        c = conn.cursor()
        c.execute('SELECT * FROM trades WHERE trade_id = ?', (trade_id,))
        trade = c.fetchone()

        if not trade:
            conn.close()
            return jsonify({'error': 'Trade not found'}), 404

        # Verify user is part of the trade
        if user not in [trade[1], trade[2]]:  # proposer, receiver
            conn.close()
            return jsonify({'error': 'User not authorized for this trade'}), 403

        # Update confirmation status
        if is_proposer:
            c.execute('UPDATE trades SET proposer_confirmed = ?, last_modified = ? WHERE trade_id = ?', 
                     (True, datetime.now(), trade_id))
        else:
            c.execute('UPDATE trades SET receiver_confirmed = ?, last_modified = ? WHERE trade_id = ?', 
                     (True, datetime.now(), trade_id))

        # Check if both parties confirmed
        c.execute('''SELECT proposer, receiver, proposer_confirmed, receiver_confirmed, 
                     proposer_assets, receiver_assets FROM trades WHERE trade_id = ?''', (trade_id,))
        trade_data = c.fetchone()
        
        if trade_data[2] and trade_data[3]:  # Both confirmed
            try:
                # Execute the trade
                tx_id = execute_trade(
                    trade_id, 
                    trade_data[0], 
                    trade_data[1], 
                    json.loads(trade_data[4]), 
                    json.loads(trade_data[5]), 
                    private_key if is_proposer else None, 
                    private_key if not is_proposer else None
                )
                
                c.execute('UPDATE trades SET status = ?, completed_at = ? WHERE trade_id = ?', 
                         ('completed', datetime.now(), trade_id))
                conn.commit()
                conn.close()
                
                logger.info(f"Trade {trade_id} completed successfully")
                return jsonify({
                    'trade_id': trade_id, 
                    'status': 'Trade completed', 
                    'transaction_id': tx_id
                })
                
            except Exception as e:
                conn.close()
                logger.error(f"Trade execution failed for {trade_id}: {e}")
                return jsonify({'error': str(e)}), 500

        conn.commit()
        conn.close()
        
        logger.info(f"Confirmation recorded for trade {trade_id} by {'proposer' if is_proposer else 'receiver'}")
        return jsonify({
            'trade_id': trade_id, 
            'status': 'Confirmation recorded',
            'message': 'Waiting for other party to confirm'
        })

    except Exception as e:
        logger.error(f"Error confirming trade {trade_id}: {e}")
        return jsonify({'error': 'Failed to confirm trade'}), 500

# Health check endpoint - this was missing in your original code
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000) 