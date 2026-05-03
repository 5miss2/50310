from datetime import datetime
from app import db

class ExamRecord(db.Model):
    __tablename__ = 'exam_records'
    
    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.String(20), unique=True, nullable=False)  # 体检记录编号
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    exam_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, in_progress, completed, reported
    total_price = db.Column(db.Float, default=0.0)
    payment_status = db.Column(db.String(20), default='unpaid')  # unpaid, paid, partial
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    exam_results = db.relationship('ExamResult', backref='exam_record', lazy='dynamic')
    report = db.relationship('Report', backref='exam_record', uselist=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'record_id': self.record_id,
            'patient_id': self.patient_id,
            'exam_date': self.exam_date.isoformat() if self.exam_date else None,
            'status': self.status,
            'total_price': self.total_price,
            'payment_status': self.payment_status,
            'notes': self.notes,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ExamRecord {self.record_id}>'
