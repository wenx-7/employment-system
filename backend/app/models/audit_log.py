"""
===================================================
审核日志模型
---------------------------------------------------
作用：记录每一次审核操作，实现全流程可追溯
实现：每次审核（通过/驳回）都写入一条日志
调用：被 audit_service 在审核操作时写入
===================================================
"""
from app.extensions import db
from datetime import datetime


class AuditLog(db.Model):
    """审核操作日志表"""
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    employment_id = db.Column(db.Integer, db.ForeignKey('employment_info.id'),
                              nullable=False, comment='就业信息 ID')
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'),
                            nullable=False, comment='操作人 ID')
    action = db.Column(db.String(30), nullable=False,
                       comment='操作类型：submit/approve/reject')
    from_status = db.Column(db.String(30), comment='操作前状态')
    to_status = db.Column(db.String(30), comment='操作后状态')
    comment = db.Column(db.Text, comment='审核意见')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关联
    operator = db.relationship('User', backref='audit_operations')
    employment = db.relationship('EmploymentInfo', backref='audit_logs')

    def to_dict(self):
        return {
            'id': self.id,
            'employment_id': self.employment_id,
            'operator_name': self.operator.real_name if self.operator else '',
            'action': self.action,
            'from_status': self.from_status,
            'to_status': self.to_status,
            'comment': self.comment,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
