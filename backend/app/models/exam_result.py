from datetime import datetime
from app import db

class ExamResult(db.Model):
    __tablename__ = 'exam_results'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_record_id = db.Column(db.Integer, db.ForeignKey('exam_records.id'), nullable=False)
    exam_item_id = db.Column(db.Integer, db.ForeignKey('exam_items.id'), nullable=False)
    value = db.Column(db.String(100))
    numeric_value = db.Column(db.Float)
    unit = db.Column(db.String(20))
    is_abnormal = db.Column(db.Boolean, default=False)
    abnormal_type = db.Column(db.String(10))  # high, low, positive, negative
    reference_range = db.Column(db.String(100))
    doctor_comment = db.Column(db.Text)
    examined_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    examined_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')  # pending, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    exam_item = db.relationship('ExamItem')
    
    def to_dict(self):
        return {
            'id': self.id,
            'exam_record_id': self.exam_record_id,
            'exam_item_id': self.exam_item_id,
            'value': self.value,
            'numeric_value': self.numeric_value,
            'unit': self.unit,
            'is_abnormal': self.is_abnormal,
            'abnormal_type': self.abnormal_type,
            'reference_range': self.reference_range,
            'doctor_comment': self.doctor_comment,
            'examined_by': self.examined_by,
            'examined_at': self.examined_at.isoformat() if self.examined_at else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ExamResult {self.id}>'
