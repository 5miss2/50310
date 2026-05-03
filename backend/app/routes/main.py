from flask import Blueprint, jsonify

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return jsonify({
        'message': '体检报告综合管理系统 API',
        'version': '1.0.0',
        'status': 'running'
    })

@main.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': __import__('datetime').datetime.utcnow().isoformat()
    })
