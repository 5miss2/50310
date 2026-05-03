import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Department, ExamItem, ReferenceRange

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
    
    dept_map = {}
    for dept_data in departments:
        dept = Department.query.filter_by(code=dept_data['code']).first()
        if not dept:
            dept = Department(**dept_data)
            db.session.add(dept)
            db.session.flush()
            print(f"Created department: {dept_data['name']}")
        dept_map[dept_data['code']] = dept.id
    
    # 创建默认检查项目和参考范围
    exam_items_data = [
        # 血液科项目
        {
            'code': 'WBC', 'name': '白细胞计数', 'unit': '×10⁹/L', 
            'department_code': 'XUEY', 'sort_order': 1,
            'reference': {'min_value': 4.0, 'max_value': 10.0, 'gender': 'both'}
        },
        {
            'code': 'RBC', 'name': '红细胞计数', 'unit': '×10¹²/L', 
            'department_code': 'XUEY', 'sort_order': 2,
            'reference': {'min_value': 4.0, 'max_value': 5.5, 'gender': 'male'}
        },
        {
            'code': 'RBC_F', 'name': '红细胞计数', 'unit': '×10¹²/L', 
            'department_code': 'XUEY', 'sort_order': 3,
            'reference': {'min_value': 3.5, 'max_value': 5.0, 'gender': 'female'}
        },
        {
            'code': 'HGB', 'name': '血红蛋白', 'unit': 'g/L', 
            'department_code': 'XUEY', 'sort_order': 4,
            'reference': {'min_value': 120, 'max_value': 160, 'gender': 'male'}
        },
        {
            'code': 'HGB_F', 'name': '血红蛋白', 'unit': 'g/L', 
            'department_code': 'XUEY', 'sort_order': 5,
            'reference': {'min_value': 110, 'max_value': 150, 'gender': 'female'}
        },
        {
            'code': 'PLT', 'name': '血小板计数', 'unit': '×10⁹/L', 
            'department_code': 'XUEY', 'sort_order': 6,
            'reference': {'min_value': 100, 'max_value': 300, 'gender': 'both'}
        },
        
        # 生化科项目
        {
            'code': 'ALT', 'name': '谷丙转氨酶', 'unit': 'U/L', 
            'department_code': 'SHENY', 'sort_order': 1,
            'reference': {'min_value': 0, 'max_value': 40, 'gender': 'both'}
        },
        {
            'code': 'AST', 'name': '谷草转氨酶', 'unit': 'U/L', 
            'department_code': 'SHENY', 'sort_order': 2,
            'reference': {'min_value': 0, 'max_value': 40, 'gender': 'both'}
        },
        {
            'code': 'GLU', 'name': '空腹血糖', 'unit': 'mmol/L', 
            'department_code': 'SHENY', 'sort_order': 3,
            'reference': {'min_value': 3.9, 'max_value': 6.1, 'gender': 'both'}
        },
        {
            'code': 'TC', 'name': '总胆固醇', 'unit': 'mmol/L', 
            'department_code': 'SHENY', 'sort_order': 4,
            'reference': {'min_value': 2.8, 'max_value': 5.2, 'gender': 'both'}
        },
        {
            'code': 'TG', 'name': '甘油三酯', 'unit': 'mmol/L', 
            'department_code': 'SHENY', 'sort_order': 5,
            'reference': {'min_value': 0.56, 'max_value': 1.7, 'gender': 'both'}
        },
        {
            'code': 'HDL', 'name': '高密度脂蛋白', 'unit': 'mmol/L', 
            'department_code': 'SHENY', 'sort_order': 6,
            'reference': {'min_value': 1.04, 'max_value': 1.55, 'gender': 'both'}
        },
        {
            'code': 'LDL', 'name': '低密度脂蛋白', 'unit': 'mmol/L', 
            'department_code': 'SHENY', 'sort_order': 7,
            'reference': {'min_value': 2.07, 'max_value': 3.1, 'gender': 'both'}
        },
        {
            'code': 'BUN', 'name': '尿素氮', 'unit': 'mmol/L', 
            'department_code': 'SHENY', 'sort_order': 8,
            'reference': {'min_value': 2.9, 'max_value': 8.2, 'gender': 'both'}
        },
        {
            'code': 'CR', 'name': '肌酐', 'unit': 'μmol/L', 
            'department_code': 'SHENY', 'sort_order': 9,
            'reference': {'min_value': 44, 'max_value': 133, 'gender': 'both'}
        },
        {
            'code': 'UA', 'name': '尿酸', 'unit': 'μmol/L', 
            'department_code': 'SHENY', 'sort_order': 10,
            'reference': {'min_value': 150, 'max_value': 420, 'gender': 'both'}
        },
        
        # 内科项目
        {
            'code': 'BP_SYS', 'name': '收缩压', 'unit': 'mmHg', 
            'department_code': 'NEIK', 'sort_order': 1,
            'reference': {'min_value': 90, 'max_value': 140, 'gender': 'both'}
        },
        {
            'code': 'BP_DIA', 'name': '舒张压', 'unit': 'mmHg', 
            'department_code': 'NEIK', 'sort_order': 2,
            'reference': {'min_value': 60, 'max_value': 90, 'gender': 'both'}
        },
        {
            'code': 'HR', 'name': '心率', 'unit': '次/分', 
            'department_code': 'NEIK', 'sort_order': 3,
            'reference': {'min_value': 60, 'max_value': 100, 'gender': 'both'}
        },
        {
            'code': 'TEMP', 'name': '体温', 'unit': '℃', 
            'department_code': 'NEIK', 'sort_order': 4,
            'reference': {'min_value': 36.3, 'max_value': 37.2, 'gender': 'both'}
        },
        
        # 眼科项目
        {
            'code': 'VISION_L', 'name': '左眼视力', 'unit': '', 
            'department_code': 'YANK', 'sort_order': 1,
            'reference': {'text_range': '≥1.0', 'gender': 'both'}
        },
        {
            'code': 'VISION_R', 'name': '右眼视力', 'unit': '', 
            'department_code': 'YANK', 'sort_order': 2,
            'reference': {'text_range': '≥1.0', 'gender': 'both'}
        },
        
        # 心电图
        {
            'code': 'ECG', 'name': '心电图', 'unit': '', 
            'department_code': 'XIND', 'sort_order': 1,
            'reference': {'text_range': '正常', 'gender': 'both', 'abnormal_high': '异常'}
        },
        
        # 超声科
        {
            'code': 'LIVER_US', 'name': '肝脏超声', 'unit': '', 
            'department_code': 'CHAOC', 'sort_order': 1,
            'reference': {'text_range': '正常', 'gender': 'both', 'abnormal_high': '异常'}
        },
        {
            'code': 'KIDNEY_US', 'name': '肾脏超声', 'unit': '', 
            'department_code': 'CHAOC', 'sort_order': 2,
            'reference': {'text_range': '正常', 'gender': 'both', 'abnormal_high': '异常'}
        },
        {
            'code': 'HEART_US', 'name': '心脏超声', 'unit': '', 
            'department_code': 'CHAOC', 'sort_order': 3,
            'reference': {'text_range': '正常', 'gender': 'both', 'abnormal_high': '异常'}
        },
    ]
    
    for item_data in exam_items_data:
        dept_code = item_data.pop('department_code')
        reference_data = item_data.pop('reference')
        
        dept_id = dept_map.get(dept_code)
        if not dept_id:
            continue
        
        item = ExamItem.query.filter_by(code=item_data['code']).first()
        if not item:
            item = ExamItem(**item_data, department_id=dept_id)
            db.session.add(item)
            db.session.flush()
            print(f"Created exam item: {item_data['name']}")
        
        # 创建参考范围
        ref = ReferenceRange.query.filter_by(exam_item_id=item.id).first()
        if not ref:
            ref = ReferenceRange(
                exam_item_id=item.id,
                gender=reference_data.get('gender', 'both'),
                min_value=reference_data.get('min_value'),
                max_value=reference_data.get('max_value'),
                unit=item_data.get('unit'),
                text_range=reference_data.get('text_range'),
                abnormal_high=reference_data.get('abnormal_high'),
                abnormal_low=reference_data.get('abnormal_low')
            )
            db.session.add(ref)
    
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
