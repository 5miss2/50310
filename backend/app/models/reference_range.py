from datetime import datetime
from app import db

class ReferenceRange(db.Model):
    __tablename__ = 'reference_ranges'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_item_id = db.Column(db.Integer, db.ForeignKey('exam_items.id'), nullable=False)
    gender = db.Column(db.String(10))  # male, female, both
    min_age = db.Column(db.Integer)
    max_age = db.Column(db.Integer)
    min_value = db.Column(db.Float)
    max_value = db.Column(db.Float)
    unit = db.Column(db.String(20))
    text_range = db.Column(db.String(100))  # 文本类型的参考范围，如"阴性"、"正常"
    abnormal_low = db.Column(db.String(100))  # 低于此值标记为异常
    abnormal_high = db.Column(db.String(100))  # 高于此值标记为异常
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'exam_item_id': self.exam_item_id,
            'gender': self.gender,
            'min_age': self.min_age,
            'max_age': self.max_age,
            'min_value': self.min_value,
            'max_value': self.max_value,
            'unit': self.unit,
            'text_range': self.text_range,
            'abnormal_low': self.abnormal_low,
            'abnormal_high': self.abnormal_high,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ReferenceRange {self.id}>'
