import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify
from flask_cors import CORS

try:
    from config import DevelopmentConfig
except ImportError:
    # Create a basic config if not found
    class DevelopmentConfig:
        DEBUG = True
        SECRET_KEY = 'dev-secret-key'

from routes.api import api_bp

# Create Flask app
app = Flask(__name__)

# Load configuration
app.config.from_object(DevelopmentConfig)

# Enable CORS
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:8000", "http://127.0.0.1:8000"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# Register blueprints
app.register_blueprint(api_bp)

# Error handlers
@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request', 'message': str(error)}), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found', 'message': str(error)}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error', 'message': str(error)}), 500

@app.route('/')
def index():
    return jsonify({
        'message': 'AI Portfolio Reviewer API',
        'version': '1.0.0',
        'status': 'running'
    })

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
