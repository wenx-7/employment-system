"""
===================================================
权限控制装饰器
---------------------------------------------------
作用：限制 API 接口只允许特定角色访问
实现：读取 JWT 中的用户身份，比对角色权限
调用：装饰在需要权限控制的视图函数上
===================================================
使用示例：
  @role_required('admin', 'department')
  def some_admin_api():
      pass
===================================================
"""
from functools import wraps
from flask_jwt_extended import get_jwt_identity
from app.models.user import User
from app.utils.response import error


def role_required(*allowed_roles):
    """
    角色权限装饰器
    参数：allowed_roles - 允许访问的角色名列表
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # 从 JWT Token 中获取当前用户 ID
            current_user_id = get_jwt_identity()
            user = User.query.get(current_user_id)

            if not user:
                return error('用户不存在', 401)
            if not user.is_active:
                return error('账号已被禁用', 403)
            if user.role.name not in allowed_roles:
                return error('权限不足，无法访问此功能', 403)

            return fn(*args, **kwargs)
        return wrapper
    return decorator
