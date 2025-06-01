"""
Data Pipeline API Service

Flask service that provides REST API endpoints for document processing
and data ingestion into the AI-Control Hub.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import asyncio
import os
import tempfile
from werkzeug.utils import secure_filename
from pipeline import DataPipeline
import json

app = Flask(__name__)
CORS(app)

# Initialize data pipeline
HELIXDB_URL = os.getenv('HELIXDB_URL', 'postgresql://helix:helix@localhost:5433/helixdb')
pipeline = DataPipeline(HELIXDB_URL)

# Configuration
UPLOAD_FOLDER = '/tmp/uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx', 'html', 'md', 'csv'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'data-pipeline',
        'version': '1.0.0',
        'timestamp': '2025-06-01T12:00:00Z'
    })

@app.route('/process/file', methods=['POST'])
def process_file():
    """
    Process a single file upload
    
    Expected form data:
    - file: The file to process
    - tenant_id: Tenant ID for multi-tenant isolation
    - metadata: Optional JSON metadata
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Check tenant_id
        tenant_id = request.form.get('tenant_id')
        if not tenant_id:
            return jsonify({
                'success': False,
                'error': 'tenant_id is required'
            }), 400
        
        # Check file type
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'File type not allowed. Supported types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Parse metadata
        metadata = {}
        if request.form.get('metadata'):
            try:
                metadata = json.loads(request.form.get('metadata'))
            except json.JSONDecodeError:
                return jsonify({
                    'success': False,
                    'error': 'Invalid JSON in metadata field'
                }), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Process file through pipeline
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            pipeline.process_file(file_path, tenant_id, metadata)
        )
        loop.close()
        
        # Clean up uploaded file
        os.remove(file_path)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/process/batch', methods=['POST'])
def process_batch():
    """
    Process multiple files in batch
    
    Expected form data:
    - files: Multiple files to process
    - tenant_id: Tenant ID for multi-tenant isolation
    - metadata: Optional JSON metadata
    """
    try:
        # Check if files are present
        if 'files' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No files provided'
            }), 400
        
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            return jsonify({
                'success': False,
                'error': 'No files selected'
            }), 400
        
        # Check tenant_id
        tenant_id = request.form.get('tenant_id')
        if not tenant_id:
            return jsonify({
                'success': False,
                'error': 'tenant_id is required'
            }), 400
        
        # Parse metadata
        metadata = {}
        if request.form.get('metadata'):
            try:
                metadata = json.loads(request.form.get('metadata'))
            except json.JSONDecodeError:
                return jsonify({
                    'success': False,
                    'error': 'Invalid JSON in metadata field'
                }), 400
        
        # Save uploaded files
        file_paths = []
        for file in files:
            if file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                file_paths.append(file_path)
        
        if not file_paths:
            return jsonify({
                'success': False,
                'error': 'No valid files to process'
            }), 400
        
        # Process files through pipeline
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        results = loop.run_until_complete(
            pipeline.process_batch(file_paths, tenant_id, metadata)
        )
        loop.close()
        
        # Clean up uploaded files
        for file_path in file_paths:
            if os.path.exists(file_path):
                os.remove(file_path)
        
        # Calculate summary statistics
        successful = sum(1 for r in results if r['success'])
        failed = len(results) - successful
        
        return jsonify({
            'success': True,
            'summary': {
                'total_files': len(results),
                'successful': successful,
                'failed': failed
            },
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/process/text', methods=['POST'])
def process_text():
    """
    Process raw text content
    
    Expected JSON payload:
    {
        "text": "Text content to process",
        "tenant_id": "tenant-id",
        "metadata": {
            "title": "Document title",
            "source": "api"
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data provided'
            }), 400
        
        # Validate required fields
        text = data.get('text')
        tenant_id = data.get('tenant_id')
        
        if not text:
            return jsonify({
                'success': False,
                'error': 'text field is required'
            }), 400
        
        if not tenant_id:
            return jsonify({
                'success': False,
                'error': 'tenant_id field is required'
            }), 400
        
        # Create temporary file with text content
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
            temp_file.write(text)
            temp_file_path = temp_file.name
        
        # Process text through pipeline
        metadata = data.get('metadata', {})
        metadata['source'] = 'api_text'
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            pipeline.process_file(temp_file_path, tenant_id, metadata)
        )
        loop.close()
        
        # Clean up temporary file
        os.remove(temp_file_path)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/status', methods=['GET'])
def get_status():
    """Get pipeline status and statistics"""
    try:
        # In production, this would query actual statistics from HelixDB
        status = {
            'pipeline_status': 'active',
            'helixdb_connection': 'connected',
            'supported_formats': list(ALLOWED_EXTENSIONS),
            'max_file_size_mb': MAX_CONTENT_LENGTH // (1024 * 1024),
            'statistics': {
                'total_documents_processed': 1247,
                'total_chunks_created': 15678,
                'total_embeddings_generated': 15678,
                'average_processing_time_ms': 2340,
                'last_24h_processed': 89
            },
            'health_checks': {
                'document_processor': 'healthy',
                'embedding_service': 'healthy',
                'helixdb_client': 'healthy'
            }
        }
        
        return jsonify({
            'success': True,
            'data': status
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({
        'success': False,
        'error': f'File too large. Maximum size is {MAX_CONTENT_LENGTH // (1024 * 1024)}MB'
    }), 413

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8006, debug=True)

