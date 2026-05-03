from datetime import datetime, date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.patient import Patient
from app.models.exam_record import ExamRecord

patients = Blueprint('patients', __name__)

@patients.route('', methods=['GET'])
@jwt_required()
def get_patients():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '')
    
    query = Patient.query
    
    if search:
        query = query.filter(
            db.or_(
                Patient.name.contains(search),
                Patient.patient_id.contains(search),
                Patient.id_card.contains(search),
                Patient.phone.contains(search)
            )
        )
    
    pagination = query.order_by(Patient.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'patients': [patient.to_dict() for patient in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@patients.route('/<int:patient_id>', methods=['GET'])
@jwt_required()
def get_patient(patient_id):
    patient = Patient.query.get(patient_id)
    
    if not patient:
        return jsonify({'error': '患者不存在'}), 404
    
    return jsonify(patient.to_dict()), 200

@patients.route('', methods=['POST'])
@jwt_required()
def create_patient():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请提供患者信息'}), 400
    
    required_fields = ['name', 'gender', 'birth_date', 'id_card']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'请提供 {field}'}), 400
    
    # 检查身份证号是否已存在
    if Patient.query.filter_by(id_card=data.get('id_card')).first():
        return jsonify({'error': '身份证号已存在'}), 400
    
    # 生成体检编号
    today = date.today()
    date_str = today.strftime('%Y%m%d')
    count = Patient.query.filter(Patient.patient_id.startswith(f'TJ{date_str}')).count()
    patient_id = f'TJ{date_str}{count + 1:04d}'
    
    # 解析生日
    try:
        birth_date = datetime.strptime(data.get('birth_date'), '%Y-%m-%d').date()
    except:
        return jsonify({'error': '生日格式错误，应为 YYYY-MM-DD'}), 400
    
    patient = Patient(
        patient_id=patient_id,
        name=data.get('name'),
        gender=data.get('gender'),
        birth_date=birth_date,
        id_card=data.get('id_card'),
        phone=data.get('phone'),
        email=data.get('email'),
        address=data.get('address'),
        blood_type=data.get('blood_type'),
        marital_status=data.get('marital_status'),
        occupation=data.get('occupation'),
        emergency_contact=data.get('emergency_contact'),
        emergency_phone=data.get('emergency_phone'),
        medical_history=data.get('medical_history'),
        allergic_history=data.get('allergic_history')
    )
    
    db.session.add(patient)
    db.session.commit()
    
    return jsonify({
        'message': '患者创建成功',
        'patient': patient.to_dict()
    }), 201

@patients.route('/<int:patient_id>', methods=['PUT'])
@jwt_required()
def update_patient(patient_id):
    patient = Patient.query.get(patient_id)
    
    if not patient:
        return jsonify({'error': '患者不存在'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        patient.name = data.get('name')
    if data.get('gender'):
        patient.gender = data.get('gender')
    if data.get('birth_date'):
        try:
            patient.birth_date = datetime.strptime(data.get('birth_date'), '%Y-%m-%d').date()
        except:
            return jsonify({'error': '生日格式错误，应为 YYYY-MM-DD'}), 400
    if data.get('id_card'):
        # 检查身份证号是否已被其他患者使用
        existing_patient = Patient.query.filter_by(id_card=data.get('id_card')).first()
        if existing_patient and existing_patient.id != patient.id:
            return jsonify({'error': '身份证号已被使用'}), 400
        patient.id_card = data.get('id_card')
    if data.get('phone'):
        patient.phone = data.get('phone')
    if data.get('email'):
        patient.email = data.get('email')
    if data.get('address'):
        patient.address = data.get('address')
    if data.get('blood_type'):
        patient.blood_type = data.get('blood_type')
    if data.get('marital_status'):
        patient.marital_status = data.get('marital_status')
    if data.get('occupation'):
        patient.occupation = data.get('occupation')
    if data.get('emergency_contact'):
        patient.emergency_contact = data.get('emergency_contact')
    if data.get('emergency_phone'):
        patient.emergency_phone = data.get('emergency_phone')
    if data.get('medical_history'):
        patient.medical_history = data.get('medical_history')
    if data.get('allergic_history'):
        patient.allergic_history = data.get('allergic_history')
    
    db.session.commit()
    
    return jsonify({
        'message': '患者信息更新成功',
        'patient': patient.to_dict()
    }), 200

@patients.route('/<int:patient_id>/history', methods=['GET'])
@jwt_required()
def get_patient_history(patient_id):
    patient = Patient.query.get(patient_id)
    
    if not patient:
        return jsonify({'error': '患者不存在'}), 404
    
    # 获取患者的所有体检记录
    exam_records = ExamRecord.query.filter_by(patient_id=patient_id).order_by(ExamRecord.exam_date.desc()).all()
    
    history_data = []
    for record in exam_records:
        record_dict = record.to_dict()
        # 获取该次体检的异常结果
        abnormal_results = []
        for result in record.exam_results.filter_by(is_abnormal=True).all():
            abnormal_results.append({
                'exam_item': result.exam_item.name if result.exam_item else None,
                'value': result.value,
                'reference_range': result.reference_range,
                'abnormal_type': result.abnormal_type
            })
        record_dict['abnormal_results'] = abnormal_results
        history_data.append(record_dict)
    
    return jsonify({
        'patient': patient.to_dict(),
        'exam_history': history_data
    }), 200
