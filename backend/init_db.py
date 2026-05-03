import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Department

app = create_app('development')

with app.app_context():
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
            print(f"Created department: {dept_data['name']}")
    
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
        print('Created admin user: admin / admin123')
    
    db.session.commit()
    print('Initial data created successfully.')
