from datetime import datetime, date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.report import Report
from app.models.exam_record import ExamRecord
from app.models.exam_result import ExamResult
from app.models.patient import Patient

reports = Blueprint('reports', __name__)

@reports.route('', methods=['GET'])
@jwt_required()
def get_reports():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', '')
    search = request.args.get('search', '')
    
    query = Report.query
    
    if status:
        query = query.filter_by(status=status)
    
    if search:
        # 关联患者表进行搜索
        query = query.join(ExamRecord).join(Patient).filter(
            db.or_(
                Patient.name.contains(search),
                Report.report_id.contains(search)
            )
        )
    
    pagination = query.order_by(Report.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    reports_with_data = []
    for report in pagination.items:
        report_dict = report.to_dict()
        report_dict['exam_record'] = report.exam_record.to_dict() if report.exam_record else None
        if report.exam_record and report.exam_record.patient:
            report_dict['patient'] = report.exam_record.patient.to_dict()
        reports_with_data.append(report_dict)
    
    return jsonify({
        'reports': reports_with_data,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@reports.route('/<int:report_id>', methods=['GET'])
@jwt_required()
def get_report(report_id):
    report = Report.query.get(report_id)
    
    if not report:
        return jsonify({'error': '报告不存在'}), 404
    
    report_dict = report.to_dict()
    report_dict['exam_record'] = report.exam_record.to_dict() if report.exam_record else None
    
    if report.exam_record:
        if report.exam_record.patient:
            report_dict['patient'] = report.exam_record.patient.to_dict()
        
        # 获取所有检查结果
        results = ExamResult.query.filter_by(exam_record_id=report.exam_record.id).all()
        results_with_items = []
        abnormal_results = []
        
        for result in results:
            result_dict = result.to_dict()
            result_dict['exam_item'] = result.exam_item.to_dict() if result.exam_item else None
            results_with_items.append(result_dict)
            
            if result.is_abnormal:
                abnormal_results.append(result_dict)
        
        report_dict['results'] = results_with_items
        report_dict['abnormal_results'] = abnormal_results
    
    return jsonify(report_dict), 200

@reports.route('/generate/<int:record_id>', methods=['POST'])
@jwt_required()
def generate_report(record_id):
    record = ExamRecord.query.get(record_id)
    
    if not record:
        return jsonify({'error': '体检记录不存在'}), 404
    
    # 检查是否已存在报告
    existing_report = Report.query.filter_by(exam_record_id=record_id).first()
    if existing_report:
        return jsonify({
            'message': '报告已存在',
            'report': existing_report.to_dict()
        }), 200
    
    # 生成报告编号
    today = date.today()
    date_str = today.strftime('%Y%m%d')
    count = Report.query.filter(Report.report_id.startswith(f'BG{date_str}')).count()
    report_id = f'BG{date_str}{count + 1:04d}'
    
    # 获取所有异常结果
    abnormal_results = ExamResult.query.filter_by(
        exam_record_id=record_id,
        is_abnormal=True
    ).all()
    
    # 生成初步结论
    overall_conclusion = "本次体检结果分析如下：\n"
    
    if abnormal_results:
        overall_conclusion += f"共发现 {len(abnormal_results)} 项异常指标：\n"
        for result in abnormal_results:
            item_name = result.exam_item.name if result.exam_item else "未知项目"
            abnormal_desc = "偏高" if result.abnormal_type == "high" else "偏低"
            overall_conclusion += f"- {item_name}: {result.value} (参考值: {result.reference_range}) - {abnormal_desc}\n"
    else:
        overall_conclusion += "未发现明显异常指标。\n"
    
    # 生成健康建议
    health_advice = ""
    if abnormal_results:
        health_advice += "建议：\n"
        health_advice += "1. 针对异常指标，建议咨询相关专科医生进行进一步检查和诊断。\n"
        health_advice += "2. 保持良好的生活习惯，包括规律作息、均衡饮食和适量运动。\n"
        health_advice += "3. 定期复查相关指标，关注健康变化。\n"
    else:
        health_advice += "建议继续保持良好的生活习惯，定期进行健康体检。\n"
    
    report = Report(
        report_id=report_id,
        exam_record_id=record_id,
        overall_conclusion=overall_conclusion,
        health_advice=health_advice,
        status='draft'
    )
    
    db.session.add(report)
    
    # 更新体检记录状态
    record.status = 'reported'
    
    db.session.commit()
    
    return jsonify({
        'message': '报告生成成功',
        'report': report.to_dict()
    }), 201

@reports.route('/<int:report_id>', methods=['PUT'])
@jwt_required()
def update_report(report_id):
    report = Report.query.get(report_id)
    
    if not report:
        return jsonify({'error': '报告不存在'}), 404
    
    data = request.get_json()
    
    if data.get('overall_conclusion'):
        report.overall_conclusion = data.get('overall_conclusion')
    if data.get('health_advice'):
        report.health_advice = data.get('health_advice')
    if data.get('follow_up_suggestions'):
        report.follow_up_suggestions = data.get('follow_up_suggestions')
    if data.get('doctor_signature'):
        report.doctor_signature = data.get('doctor_signature')
    if data.get('status'):
        valid_statuses = ['draft', 'reviewed', 'finalized']
        if data.get('status') not in valid_statuses:
            return jsonify({'error': f'无效的状态，有效值为: {valid_statuses}'}), 400
        report.status = data.get('status')
        
        if data.get('status') == 'reviewed':
            report.reviewed_by = get_jwt_identity()
            report.reviewed_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': '报告更新成功',
        'report': report.to_dict()
    }), 200

@reports.route('/compare/<int:patient_id>', methods=['GET'])
@jwt_required()
def compare_reports(patient_id):
    patient = Patient.query.get(patient_id)
    
    if not patient:
        return jsonify({'error': '患者不存在'}), 404
    
    # 获取患者的所有体检记录和报告
    records = ExamRecord.query.filter_by(
        patient_id=patient_id
    ).filter(
        ExamRecord.status == 'reported'
    ).order_by(ExamRecord.exam_date).all()
    
    comparison_data = {
        'patient': patient.to_dict(),
        'exams': []
    }
    
    for record in records:
        exam_data = {
            'exam_record': record.to_dict(),
            'report': None,
            'results': []
        }
        
        # 获取报告
        report = Report.query.filter_by(exam_record_id=record.id).first()
        if report:
            exam_data['report'] = report.to_dict()
        
        # 获取检查结果
        results = ExamResult.query.filter_by(exam_record_id=record.id).all()
        for result in results:
            result_dict = result.to_dict()
            result_dict['exam_item'] = result.exam_item.to_dict() if result.exam_item else None
            exam_data['results'].append(result_dict)
        
        comparison_data['exams'].append(exam_data)
    
    return jsonify(comparison_data), 200
