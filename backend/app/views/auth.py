"""
===================================================
用户认证 API 蓝图
---------------------------------------------------
路由：/api/auth
作用：处理用户登录、注册、个人信息等认证相关接口
调用：被前端 auth.js 调用
===================================================
API 列表：
  POST   /login          用户登录
  POST   /register       用户注册
  GET    /info           获取当前用户信息
  PUT    /password       修改密码
  POST   /logout         用户登出
===================================================
"""
from flask import Blueprint, request
from app.utils.response import success, error
from app.services.auth_service import AuthService

bp = Blueprint('auth', __name__)


@bp.route('/login', methods=['POST'])
def login():
    """
    用户登录接口
    
    Request Body:
        {
            "username": "学号/工号",
            "password": "密码"
        }
    
    Response:
        {
            "success": True,
            "code": 200,
            "message": "登录成功",
            "data": {
                "token": "JWT Token",
                "user": {...}
            }
        }
    """
    data = request.get_json()
    
    # 验证必填字段
    if not data.get('username') or not data.get('password'):
        return error('用户名和密码为必填项')
    
    # 调用认证服务
    result, err = AuthService.login(data['username'], data['password'])
    
    if not result:
        return error(err or '用户名或密码错误', 401)
    
    return success(result, '登录成功')


@bp.route('/register', methods=['POST'])
def register():
    """
    用户注册接口
    
    Request Body:
        {
            "username": "学号",
            "password": "密码",
            "real_name": "姓名",
            "phone": "手机号",
            "email": "邮箱",
            "college": "学院",
            "major": "专业",
            "class_name": "班级"
        }
    """
    data = request.get_json()
    
    # 验证字段
    if not data.get('username') or not data.get('real_name') or not data.get('password'):
        return error('用户名、姓名和密码为必填项')
    if len(data.get('password', '')) < 6:
        return error('密码长度至少为 6 位')
    
    # 调用注册服务
    result, err = AuthService.register(data)
    
    if result:
        return success(message='注册成功')
    else:
        return error(err or '注册失败')


@bp.route('/info', methods=['GET'])
def get_info():
    """获取当前登录用户信息（需要从 JWT 中获取）"""
    from flask_jwt_extended import get_jwt_identity
    from app.models.user import User
    
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return error('用户不存在', 404)
    
    return success(user.to_dict())


@bp.route('/password', methods=['PUT'])
def change_password():
    """修改密码"""
    from flask_jwt_extended import get_jwt_identity
    from app.extensions import db
    
    data = request.get_json()
    old_password = data.get('old_password')
    new_password = data.get('new_password')
    
    if not old_password or not new_password:
        return error('请输入原密码和新密码')
    
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user.check_password(old_password):
        return error('原密码错误', 400)
    
    user.set_password(new_password)
    db.session.commit()
    
    return success(message='密码修改成功')


@bp.route('/logout', methods=['POST'])
def logout():
    """
    用户登出接口
    清除 JWT token（前端负责清除 localStorage）
    """
    return success(message='登出成功')
