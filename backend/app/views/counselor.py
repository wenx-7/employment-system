"""
===================================================
辅导员 API 模块
---------------------------------------------------
作用：查看待审核列表、初审通过/驳回
实现：仅 counselor 角色可访问，只能审核本学院学生
调用：前端 ReviewList.vue 和 ReviewDetail.vue 调用
===================================================
"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.decorators import role_required
from app.utils.response import success, error
from app.services.audit_service import AuditService
from app.models.user import User
from app.models.student import EmploymentInfo

bp = Blueprint('counselor', __name__)


@bp.route('/pending', methods=['GET'])
@jwt_required()
@role_required('counselor')
def get_pending_list():
    """
    GET /api/counselor/pending?page=1
    获取本学院待初审的就业信息列表
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 20, type=int)  # 修复：接收 size 参数

    result = AuditService.get_pending_list(
        user=user,  # 传递用户对象，自动过滤
        status='submitted',
        page=page,
        per_page=size
    )
    return success(result)


@bp.route('/detail/<int:emp_id>', methods=['GET'])
@jwt_required()
@role_required('counselor')
def get_detail(emp_id):
    """
    GET /api/counselor/detail/{emp_id}
    获取就业信息详情
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    result, err = AuditService.get_employment_detail(emp_id, user)
    if err:
        return error(err)
    return success(result)


@bp.route('/review/<int:emp_id>', methods=['POST'])
@jwt_required()
@role_required('counselor')
def review(emp_id):
    """
    POST /api/counselor/review/{emp_id}
    初审操作
    请求体：{"action": "approve/reject", "comment": "审核意见"}
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    data = request.get_json()

    action = data.get('action')
    comment = data.get('comment', '')

    if action not in ('approve', 'reject'):
        return error('无效的审核操作')

    result, err = AuditService.counselor_review(
        user, emp_id, action, comment)
    if err:
        return error(err)
    return success(result, '审核操作完成')


@bp.route('/students', methods=['GET'])
@jwt_required()
@role_required('counselor')
def get_students():
    """
    GET /api/counselor/students
    获取本班级学生就业信息列表（用于班级统计）
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    # 获取本班级所有学生的就业信息
    query = EmploymentInfo.query.filter_by(class_name=user.class_name)
    
    # 获取所有数据（不分页）
    students = query.order_by(EmploymentInfo.submitted_at.desc()).all()
    
    return success({
        'items': [s.to_dict() for s in students],
        'total': len(students)
    })
