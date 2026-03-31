"""
===================================================
认证业务服务
---------------------------------------------------
作用：处理用户注册、登录逻辑
实现：验证账号密码 -> 生成 JWT Token -> 返回用户信息
调用：被 views/auth.py 调用
===================================================
"""
from flask_jwt_extended import create_access_token
from app.extensions import db
from app.models.user import User, Role


class AuthService:

    @staticmethod
    def login(username, password):
        """
        用户登录
        流程：查找用户 -> 验证密码 -> 生成 Token
        """
        user = User.query.filter_by(username=username).first()
        if not user:
            return None, '账号不存在'
        if not user.is_active:
            return None, '账号已被禁用，请联系管理员'
        if not user.check_password(password):
            return None, '密码错误'

        # 生成 JWT Token（包含用户 ID，后续请求通过此 Token 鉴权）
        token = create_access_token(identity=user.id)

        return {
            'token': token,
            'user': user.to_dict()
        }, None

    @staticmethod
    def register(data):
        """
        用户注册
        流程：校验重复 -> 创建用户 -> 设置角色
        """
        if User.query.filter_by(username=data['username']).first():
            return None, '该账号已被注册'

        # 默认注册为学生角色
        role = Role.query.filter_by(name='student').first()
        if not role:
            return None, '系统角色未初始化'

        user = User(
            username=data['username'],
            real_name=data['real_name'],
            college=data.get('college', ''),
            major=data.get('major', ''),
            class_name=data.get('class_name', ''),
            phone=data.get('phone', ''),
            email=data.get('email', ''),
            role_id=role.id
        )
        user.set_password(data['password'])

        db.session.add(user)
        db.session.commit()

        return user.to_dict(), None
