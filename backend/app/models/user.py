"""
===================================================
用户与角色模型
---------------------------------------------------
作用：存储系统用户信息和角色权限
实现：User 表存用户、Role 表存角色，多对一关联
调用：被 auth_service 和 decorators 引用做登录和鉴权
===================================================
角色定义（对应开题报告四类用户）：
  - student: 普通用户（毕业生）
  - counselor  : 辅导员
  - department : 院系就业管理员
  - admin      : 超级管理员
===================================================
"""
from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class Role(db.Model):
    """
    角色表
    -------
    系统预置四种角色，控制不同用户可访问的功能模块
    """
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False,
                     comment='角色标识：student/counselor/department/admin')
    display_name = db.Column(db.String(50), nullable=False,
                             comment='角色显示名称')
    description = db.Column(db.String(200), comment='角色描述')

    # 反向关联：一个角色对应多个用户
    users = db.relationship('User', backref='role', lazy='dynamic')


class User(db.Model):
    """
    用户表
    -------
    存储所有系统用户的账号信息
    密码使用 werkzeug 的 pbkdf2_sha256 加密存储
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False,
                         comment='登录账号（学号/工号）')
    password_hash = db.Column(db.String(256), nullable=False,
                              comment='加密后的密码')
    real_name = db.Column(db.String(50), nullable=False,
                          comment='真实姓名')
    phone = db.Column(db.String(20), comment='联系电话')
    email = db.Column(db.String(100), comment='电子邮箱')
    college = db.Column(db.String(100), comment='所属学院')
    major = db.Column(db.String(100), comment='所属专业')
    class_name = db.Column(db.String(50), comment='所属班级')
    # ===== 组织架构归属（用于辅导员和院系管理员）=====
    # organization_code: 存储学院或专业的名称（如：'数学与计算机科学学院'）
    # organization_type: 'college'（学院）或 'major'（专业）
    # 注意：辅导员和院系管理员必须设置 organization_code
    organization_code = db.Column(db.String(100), comment='组织机构代码/学院名称')
    organization_type = db.Column(db.String(20), 
                                   comment='组织类型：college（学院）/major（专业）')
    
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False,
                        comment='角色 ID，关联 roles 表')
    is_active = db.Column(db.Boolean, default=True, comment='账号是否启用')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def set_password(self, password):
        """加密存储密码"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """转换为字典（API 返回用）"""
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'phone': self.phone,
            'email': self.email,
            'college': self.college,
            'major': self.major,
            'class_name': self.class_name,
            'organization_code': self.organization_code,
            'organization_type': self.organization_type,
            'role': self.role.name if self.role else None,
            'role_display': self.role.display_name if self.role else None,
            'is_active': self.is_active,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
