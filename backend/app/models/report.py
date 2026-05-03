from datetime import datetime
from app import db

class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.String(20), unique=True, nullable=False)  # 报告编号
    exam_record_id = db.Column(db.Integer, db.ForeignKey('exam_records.id'), nullable=False)
    overall_conclusion = db.Column(db.Text)
    health_advice = db.Column(db.Text)
    follow_up_suggestions = db.Column(db.Text)
    doctor_signature = db.Column(db.String(100))
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    reviewed_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='draft')  # draft, reviewed, finalized
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'report_id': self.report_id,
            'exam_record_id': self.exam_record_id,
            'overall_conclusion': self.overall_conclusion,
            'health_advice': self.health_advice,
            'follow_up_suggestions': self.follow_up_suggestions,
            'doctor_signature': self.doctor_signature,
            'reviewed_by': self.reviewed_by,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Report {self.report_id}>'
