import os
from app import create_app, db
from app.models import User, Patient, Department, ExamItem, ExamRecord, ExamResult, Report, ReferenceRange

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Patient': Patient,
        'Department': Department,
        'ExamItem': ExamItem,
        'ExamRecord': ExamRecord,
        'ExamResult': ExamResult,
        'Report': Report,
        'ReferenceRange': ReferenceRange
    }

@app.cli.command()
def init_db():
    """Initialize the database."""
    db.create_all()
    print('Database initialized.')
    
    # 创建默认部门
    departments = [
        {'code': 'NEIK', 'name': '内科', 'sort_order': 1},
        {'code': 'WAIK', 'name': '外科', 'sort_order': 2},
        {'code': 'YANK', 'name': '眼科', 'sort_order': 3},
        {'code': 'EBHK', 'name': '耳鼻喉科', 'sort_order': 4},
        {'code': 'KOUK', 'name': '口腔科', 'sort_order': 5},
        {'code': 'XUEY', 'name': '血液科', 'sort_order': 6},
        {'code': 'SHENY', 'name': '生化科', 'sort_order': 7},
        {'code': 'YINGX', 'name': '影像科', 'sort_order': 8},
        {'code': 'XIND', 'name': '心电图', 'sort_order': 9},
        {'code': 'CHAOC', 'name': '超声科', 'sort_order': 10}
    ]
    
    for dept_data in departments:
        dept = Department.query.filter_by(code=dept_data['code']).first()
        if not dept:
            dept = Department(**dept_data)
            db.session.add(dept)
    
    # 创建默认管理员用户
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            name='系统管理员',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
    
    db.session.commit()
    print('Initial data created.')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
