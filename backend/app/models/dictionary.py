"""
===================================================
数据字典模型
---------------------------------------------------
作用：维护系统中的下拉选项和枚举值（学院、行业、省份等）
实现：按 type 分类存储，前端动态加载选项
调用：被前端表单和 chart_service引用
===================================================
"""
from app.extensions import db


class Dictionary(db.Model):
    """系统数据字典"""
    __tablename__ = 'dictionaries'

    id = db.Column(db.Integer, primary_key=True)
    dict_type = db.Column(db.String(50), nullable=False,
                          comment='字典类型：college/industry/province 等')
    dict_key = db.Column(db.String(50), nullable=False, comment='键')
    dict_value = db.Column(db.String(100), nullable=False, comment='值')
    sort_order = db.Column(db.Integer, default=0, comment='排序')
    is_active = db.Column(db.Boolean, default=True)
        
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'dict_type': self.dict_type,
            'dict_key': self.dict_key,
            'dict_value': self.dict_value,
            'sort_order': self.sort_order,
            'is_active': self.is_active
        }
