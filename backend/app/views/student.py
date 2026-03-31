"""
===================================================
学生端 API 模块
---------------------------------------------------
作用：学生录入就业信息、提交审核、查询审核进度
实现：仅 student 角色可访问
调用：前端 InfoForm.vue 和 MyStatus.vue 调用
===================================================
"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.decorators import role_required
from app.utils.response import success, error
from app.services.employment_service import EmploymentService
from app.models.user import User
from app.models.student import EmploymentInfo

bp = Blueprint('student', __name__)


@bp.route('/info', methods=['GET'])
@jwt_required()
@role_required('student')
def get_my_info():
    """
    GET /api/student/info
    获取当前学生的就业信息
    """
    user_id = get_jwt_identity()
    info = EmploymentInfo.query.filter_by(user_id=user_id).first()
    if not info:
        return success(None, '暂未填写就业信息')
    return success(info.to_dict())


@bp.route('/info', methods=['POST'])
@jwt_required()
@role_required('student')
def save_info():
    """
    POST /api/student/info
    保存/更新就业信息（草稿状态）
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    data = request.get_json()

    result, err = EmploymentService.save_info(user, data)
    if err:
        return error(err)
    return success(result, '保存成功')


@bp.route('/submit', methods=['POST'])
@jwt_required()
@role_required('student')
def submit_review():
    """
    POST /api/student/submit
    提交就业信息进入审核流程
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    result, err = EmploymentService.submit_for_review(user)
    if err:
        return error(err)
    return success(result, '提交成功，等待辅导员审核')


@bp.route('/audit-logs', methods=['GET'])
@jwt_required()
@role_required('student')
def get_audit_logs():
    """
    GET /api/student/audit-logs
    查询本人的审核记录（流程追溯）
    """
    user_id = get_jwt_identity()
    info = EmploymentInfo.query.filter_by(user_id=user_id).first()
    if not info:
        return success([])
    logs = [log.to_dict() for log in info.audit_logs]
    return success(logs)


@bp.route('/status', methods=['GET'])
@jwt_required()
@role_required('student')
def get_audit_status():
    """
    GET /api/student/status
    获取当前学生的审核状态
    """
    user_id = get_jwt_identity()
    info = EmploymentInfo.query.filter_by(user_id=user_id).first()
    
    if not info:
        return success({
            'audit_status': 'draft',
            'audit_comment': '',
            'submitted_at': None
        })
    
    return success({
        'audit_status': info.audit_status,
        'audit_comment': info.audit_comment,
        'submitted_at': info.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if info.submitted_at else None
    })
