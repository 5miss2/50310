from datetime import datetime, date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.exam_record import ExamRecord
from app.models.exam_result import ExamResult
from app.models.exam_item import ExamItem
from app.models.patient import Patient
from app.models.reference_range import ReferenceRange

exams = Blueprint('exams', __name__)

@exams.route('/records', methods=['GET'])
@jwt_required()
def get_exam_records():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', '')
    search = request.args.get('search', '')
    
    query = ExamRecord.query
    
    if status:
        query = query.filter_by(status=status)
    
    if search:
        # 关联患者表进行搜索
        query = query.join(Patient).filter(
            db.or_(
                Patient.name.contains(search),
                ExamRecord.record_id.contains(search)
            )
        )
    
    pagination = query.order_by(ExamRecord.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    records_with_patients = []
    for record in pagination.items:
        record_dict = record.to_dict()
        record_dict['patient'] = record.patient.to_dict() if record.patient else None
        records_with_patients.append(record_dict)
    
    return jsonify({
        'records': records_with_patients,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@exams.route('/records/<int:record_id>', methods=['GET'])
@jwt_required()
def get_exam_record(record_id):
    record = ExamRecord.query.get(record_id)
    
    if not record:
        return jsonify({'error': '体检记录不存在'}), 404
    
    record_dict = record.to_dict()
    record_dict['patient'] = record.patient.to_dict() if record.patient else None
    
    # 获取所有检查结果
    results = ExamResult.query.filter_by(exam_record_id=record_id).all()
    results_with_items = []
    for result in results:
        result_dict = result.to_dict()
        result_dict['exam_item'] = result.exam_item.to_dict() if result.exam_item else None
        results_with_items.append(result_dict)
    
    record_dict['results'] = results_with_items
    
    return jsonify(record_dict), 200

@exams.route('/records', methods=['POST'])
@jwt_required()
def create_exam_record():
    data = request.get_json()
    
    if not data or not data.get('patient_id'):
        return jsonify({'error': '请提供患者ID'}), 400
    
    patient = Patient.query.get(data.get('patient_id'))
    if not patient:
        return jsonify({'error': '患者不存在'}), 404
    
    # 生成体检记录编号
    today = date.today()
    date_str = today.strftime('%Y%m%d')
    count = ExamRecord.query.filter(ExamRecord.record_id.startswith(f'TJ{date_str}')).count()
    record_id = f'TJ{date_str}{count + 1:04d}'
    
    exam_date = today
    if data.get('exam_date'):
        try:
            exam_date = datetime.strptime(data.get('exam_date'), '%Y-%m-%d').date()
        except:
            pass
    
    record = ExamRecord(
        record_id=record_id,
        patient_id=data.get('patient_id'),
        exam_date=exam_date,
        status='pending',
        total_price=data.get('total_price', 0.0),
        payment_status=data.get('payment_status', 'unpaid'),
        notes=data.get('notes'),
        created_by=get_jwt_identity()
    )
    
    db.session.add(record)
    db.session.commit()
    
    # 如果有检查项目，创建检查结果
    if data.get('exam_item_ids'):
        for item_id in data.get('exam_item_ids'):
            exam_item = ExamItem.query.get(item_id)
            if exam_item:
                result = ExamResult(
                    exam_record_id=record.id,
                    exam_item_id=item_id,
                    unit=exam_item.unit,
                    status='pending'
                )
                db.session.add(result)
        
        db.session.commit()
    
    return jsonify({
        'message': '体检记录创建成功',
        'record': record.to_dict()
    }), 201

@exams.route('/records/<int:record_id>/status', methods=['PUT'])
@jwt_required()
def update_exam_status(record_id):
    record = ExamRecord.query.get(record_id)
    
    if not record:
        return jsonify({'error': '体检记录不存在'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    
    valid_statuses = ['pending', 'in_progress', 'completed', 'reported']
    if new_status not in valid_statuses:
        return jsonify({'error': f'无效的状态，有效值为: {valid_statuses}'}), 400
    
    record.status = new_status
    db.session.commit()
    
    return jsonify({
        'message': '状态更新成功',
        'record': record.to_dict()
    }), 200

@exams.route('/results/<int:result_id>', methods=['GET'])
@jwt_required()
def get_exam_result(result_id):
    result = ExamResult.query.get(result_id)
    
    if not result:
        return jsonify({'error': '检查结果不存在'}), 404
    
    result_dict = result.to_dict()
    result_dict['exam_item'] = result.exam_item.to_dict() if result.exam_item else None
    result_dict['exam_record'] = result.exam_record.to_dict() if result.exam_record else None
    
    return jsonify(result_dict), 200

@exams.route('/results/<int:result_id>', methods=['PUT'])
@jwt_required()
def update_exam_result(result_id):
    result = ExamResult.query.get(result_id)
    
    if not result:
        return jsonify({'error': '检查结果不存在'}), 404
    
    data = request.get_json()
    
    if data.get('value') is not None:
        result.value = data.get('value')
        
        # 尝试转换为数值
        try:
            result.numeric_value = float(data.get('value'))
        except:
            result.numeric_value = None
        
        # 检查是否异常
        if result.exam_item and result.exam_record and result.exam_record.patient:
            patient = result.exam_record.patient
            exam_item = result.exam_item
            
            # 查找参考范围
            reference_range = ReferenceRange.query.filter_by(
                exam_item_id=exam_item.id
            ).filter(
                db.or_(
                    ReferenceRange.gender == patient.gender,
                    ReferenceRange.gender == 'both'
                )
            ).first()
            
            if reference_range:
                result.reference_range = reference_range.text_range or f'{reference_range.min_value}-{reference_range.max_value} {reference_range.unit or ""}'
                
                # 检查数值异常
                if result.numeric_value is not None and reference_range.min_value is not None and reference_range.max_value is not None:
                    if result.numeric_value < reference_range.min_value:
                        result.is_abnormal = True
                        result.abnormal_type = 'low'
                    elif result.numeric_value > reference_range.max_value:
                        result.is_abnormal = True
                        result.abnormal_type = 'high'
                    else:
                        result.is_abnormal = False
                        result.abnormal_type = None
                elif reference_range.abnormal_low or reference_range.abnormal_high:
                    # 检查文本异常
                    if reference_range.abnormal_low and result.value == reference_range.abnormal_low:
                        result.is_abnormal = True
                        result.abnormal_type = 'low'
                    elif reference_range.abnormal_high and result.value == reference_range.abnormal_high:
                        result.is_abnormal = True
                        result.abnormal_type = 'high'
                    else:
                        result.is_abnormal = False
                        result.abnormal_type = None
    
    if data.get('unit'):
        result.unit = data.get('unit')
    if data.get('doctor_comment'):
        result.doctor_comment = data.get('doctor_comment')
    if data.get('status'):
        result.status = data.get('status')
        if data.get('status') == 'completed':
            result.examined_by = get_jwt_identity()
            result.examined_at = datetime.utcnow()
    
    db.session.commit()
    
    # 检查该体检记录的所有结果是否都已完成
    record = result.exam_record
    if record:
        pending_results = ExamResult.query.filter_by(
            exam_record_id=record.id,
            status='pending'
        ).count()
        
        if pending_results == 0 and record.status == 'in_progress':
            record.status = 'completed'
            db.session.commit()
    
    return jsonify({
        'message': '检查结果更新成功',
        'result': result.to_dict()
    }), 200

@exams.route('/items', methods=['GET'])
@jwt_required()
def get_exam_items():
    department_id = request.args.get('department_id', type=int)
    
    query = ExamItem.query.filter_by(status='active')
    
    if department_id:
        query = query.filter_by(department_id=department_id)
    
    items = query.order_by(ExamItem.sort_order).all()
    
    return jsonify([item.to_dict() for item in items]), 200

@exams.route('/items/<int:item_id>', methods=['GET'])
@jwt_required()
def get_exam_item(item_id):
    item = ExamItem.query.get(item_id)
    
    if not item:
        return jsonify({'error': '检查项目不存在'}), 404
    
    return jsonify(item.to_dict()), 200

@exams.route('/records/<int:record_id>/add-items', methods=['POST'])
@jwt_required()
def add_items_to_record(record_id):
    record = ExamRecord.query.get(record_id)
    
    if not record:
        return jsonify({'error': '体检记录不存在'}), 404
    
    if record.status == 'reported':
        return jsonify({'error': '该体检记录已生成报告，无法添加检查项目'}), 400
    
    data = request.get_json()
    
    if not data or not data.get('item_ids'):
        return jsonify({'error': '请提供要添加的检查项目ID列表'}), 400
    
    added_count = 0
    for item_id in data.get('item_ids'):
        exam_item = ExamItem.query.get(item_id)
        if exam_item:
            existing_result = ExamResult.query.filter_by(
                exam_record_id=record_id,
                exam_item_id=item_id
            ).first()
            
            if not existing_result:
                result = ExamResult(
                    exam_record_id=record_id,
                    exam_item_id=item_id,
                    unit=exam_item.unit,
                    status='pending'
                )
                db.session.add(result)
                added_count += 1
    
    db.session.commit()
    
    return jsonify({
        'message': f'成功添加 {added_count} 个检查项目',
        'added_count': added_count
    }), 200
