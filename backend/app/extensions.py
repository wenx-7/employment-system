"""
===================================================
Flask 扩展统一初始化
---------------------------------------------------
作用：集中创建扩展实例，避免循环导入
实现：先创建实例，在工厂函数中再 init_app 绑定
调用：被 app/__init__.py和各models/views模块导入使用
===================================================
"""
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_migrate import Migrate

# 数据库 ORM（操作 MySQL 的核心工具）
db = SQLAlchemy()

# JWT 认证管理器（生成和验证 Token）
jwt = JWTManager()

# 跨域资源共享（允许 Vue 前端访问 Flask 后端）
cors = CORS()

# 数据库迁移（表结构变更时使用）
migrate = Migrate()
