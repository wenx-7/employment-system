"""
===================================================
就业信息业务服务
---------------------------------------------------
作用：学生录入/修改就业信息、提交审核
实现：校验权限 -> 创建/更新记录 -> 变更审核状态
调用：被 views/student.py 调用
===================================================
"""
from app.extensions import db
from app.models.student import EmploymentInfo
from app.models.audit_log import AuditLog
from datetime import datetime


class EmploymentService:

    @staticmethod
    def save_info(user, data):
        """
        学生保存就业信息（草稿或更新）
        - 如果已有记录则更新
        - 如果没有则新建
        - 只有 draft/counselor_rejected 状态才可修改
        """
        info = EmploymentInfo.query.filter_by(user_id=user.id).first()

        if info and info.audit_status not in ('draft', 'counselor_rejected','dept_rejected'):
            return None, '当前状态不允许修改，请联系辅导员'

        if not info:
            info = EmploymentInfo(user_id=user.id)

        # 批量更新字段
        updatable_fields = [
            'student_id', 'name', 'gender', 'college', 'major',
            'class_name', 'graduation_year', 'employ_status',
            'company_name', 'company_type', 'industry', 'job_title',
            'province', 'city', 'salary_range', 'is_major_matched',
            'further_education', 'other_description'
        ]
        for field in updatable_fields:
            if field in data:
                setattr(info, field, data[field])

        info.audit_status = 'draft'
        db.session.add(info)
        db.session.commit()

        return info.to_dict(), None

    @staticmethod
    def submit_for_review(user):
        """
        学生提交审核
        状态流转：draft -> submitted
        """
        info = EmploymentInfo.query.filter_by(user_id=user.id).first()
        if not info:
            return None, '请先填写就业信息'
        if info.audit_status not in ('draft', 'counselor_rejected','dept_rejected'):
            return None, '当前状态无法提交'

        old_status = info.audit_status
        info.audit_status = 'submitted'
        info.submitted_at = datetime.utcnow()

        # 写入审核日志
        log = AuditLog(
            employment_id=info.id,
            operator_id=user.id,
            action='submit',
            from_status=old_status,
            to_status='submitted',
            comment='学生提交审核'
        )
        db.session.add(log)
        db.session.commit()

        return info.to_dict(), None
