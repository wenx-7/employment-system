"""
===================================================
院系管理员 API 模块
---------------------------------------------------
作用：终审已通过初审的就业信息、查看院系统计
实现：仅 department 角色可访问
调用：前端 FinalReview.vue 和 CollegeStats.vue 调用
===================================================
"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.decorators import role_required
from app.utils.response import success, error
from app.services.audit_service import AuditService
from app.services.chart_service import ChartService
from app.models.user import User

bp = Blueprint('department', __name__)


@bp.route('/pending', methods=['GET'])
@jwt_required()
@role_required('department')
def get_pending_final():
    """
    GET /api/department/pending?page=1
    获取待终审列表（辅导员已通过的）
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 20, type=int)  # 修复：接收 size 参数

    result = AuditService.get_pending_list(
        user=user,  # 传递用户对象，自动过滤
        status='counselor_approved',
        page=page,
        per_page=size
    )
    return success(result)


@bp.route('/detail/<int:emp_id>', methods=['GET'])
@jwt_required()
@role_required('department')
def get_detail(emp_id):
    """
    GET /api/department/detail/{emp_id}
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
@role_required('department')
def final_review(emp_id):
    """
    POST /api/department/review/{emp_id}
    终审操作
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    data = request.get_json()

    result, err = AuditService.department_review(
        user, emp_id, data.get('action'), data.get('comment', ''))
    if err:
        return error(err)
    return success(result, '终审操作完成')


@bp.route('/stats', methods=['GET'])
@jwt_required()
@role_required('department', 'admin')
def college_stats():
    """
    GET /api/department/stats
    获取各学院就业统计数据
    院系管理员只能查看本学院数据，admin 可以查看所有学院
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    # 根据用户角色返回不同的统计数据
    if user.role.name == 'department':
        # 院系管理员：只看本学院
        return success(ChartService.get_college_stats_for_user(user))
    else:
        # admin：查看所有学院
        return success(ChartService.get_college_stats())
