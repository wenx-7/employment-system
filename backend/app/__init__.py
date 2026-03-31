"""
===================================================
Flask 应用工厂模块
---------------------------------------------------
作用：创建并配置 Flask 应用实例
实现：工厂模式，便于测试和多实例部署
调用：被 wsgi.py 调用创建应用实例
===================================================
"""
import os
from dotenv import load_dotenv

# 先加载环境变量（必须在导入 Config 之前）
load_dotenv()

from flask import Flask
from config import Config
from app.extensions import db, jwt, cors, migrate


def create_app():
    """
    创建 Flask 应用实例
    流程：加载配置 -> 初始化扩展 -> 注册蓝图 -> 创建数据表
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # ========== 1. 初始化 Flask 扩展 ==========
    # 每个扩展在 extensions.py 中创建，这里绑定到 app
    db.init_app(app)           # SQLAlchemy 数据库 ORM
    jwt.init_app(app)          # JWT Token 认证
    cors.init_app(app)         # 跨域支持（前后端分离必须）
    migrate.init_app(app, db)  # 数据库迁移工具

    # ========== 2. 注册所有蓝图（API 路由模块） ==========
    # 每个蓝图对应一个功能模块，URL 前缀区分模块
    from app.views.auth import bp as auth_bp
    from app.views.student import bp as student_bp
    from app.views.counselor import bp as counselor_bp
    from app.views.department import bp as dept_bp
    from app.views.admin import bp as admin_bp
    from app.views.chart import bp as chart_bp
    from app.views.ai_analysis import bp as ai_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(counselor_bp, url_prefix='/api/counselor')
    app.register_blueprint(dept_bp, url_prefix='/api/department')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(chart_bp, url_prefix='/api/chart')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')

    # ========== 2.5 添加根路由 ==========
    @app.route('/')
    def index():
        """根路由，显示 API 信息"""
        from flask import jsonify
        return jsonify({
            'message': '毕业生就业信息管理系统 API',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'auth': '/api/auth',
                'student': '/api/student',
                'counselor': '/api/counselor',
                'department': '/api/department',
                'admin': '/api/admin',
                'chart': '/api/chart',
                'ai': '/api/ai'
            }
        })

    # ========== 3. 首次启动时创建数据表并加载种子数据 ==========
    with app.app_context():
        print(f"DB URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
        from app.models import user, student, audit_log, dictionary
        db.create_all()

        # 初始化默认管理员和数据字典
        from app.seeds.init_data import seed_all
        seed_all()

    return app
