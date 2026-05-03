from datetime import datetime
from app import db

class ExamItem(db.Model):
    __tablename__ = 'exam_items'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    unit = db.Column(db.String(20))
    price = db.Column(db.Float, default=0.0)
    description = db.Column(db.Text)
    sort_order = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='active')  # active, inactive
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    reference_ranges = db.relationship('ReferenceRange', backref='exam_item', lazy='dynamic')
    
    def to_dict(self):
        # 获取参考范围
        reference_range = self.reference_ranges.first()
        reference_range_text = ''
        if reference_range:
            if reference_range.text_range:
                reference_range_text = reference_range.text_range
            elif reference_range.min_value is not None and reference_range.max_value is not None:
                reference_range_text = f'{reference_range.min_value}-{reference_range.max_value} {reference_range.unit or ""}'
        
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'department_id': self.department_id,
            'department': self.department.to_dict() if self.department else None,
            'unit': self.unit,
            'price': self.price,
            'description': self.description,
            'reference_range': reference_range_text,
            'sort_order': self.sort_order,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ExamItem {self.name}>'
