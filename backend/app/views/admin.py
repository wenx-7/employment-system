"""
===================================================
超级管理员 API 模块
---------------------------------------------------
作用：用户管理、权限分配、数据导出、系统配置
实现：仅 admin 角色可访问
调用：前端 UserManage.vue/SystemConfig.vue 调用
===================================================
"""
from flask import Blueprint, request, send_file
from datetime import datetime
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.decorators import role_required
from app.utils.response import success, error
from app.extensions import db
from app.models.user import User, Role
from app.models.audit_log import AuditLog
from app.models.dictionary import Dictionary
from app.services.export_service import ExportService
from app.services.import_service import ImportService
from app.services.backup_service import BackupService
import os
from dotenv import load_dotenv

bp = Blueprint('admin', __name__)


@bp.route('/users', methods=['GET'])
@jwt_required()
@role_required('admin')
def list_users():
    """
    GET /api/admin/users?page=1&role=student
    分页获取用户列表，支持按角色筛选
    """
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 20, type=int)  # 修复：接收前端传来的 size 参数
    role_filter = request.args.get('role', None)

    query = User.query
    if role_filter:
        query = query.join(Role).filter(Role.name == role_filter)

    pagination = query.paginate(page=page, per_page=size, error_out=False)

    return success({
        'items': [u.to_dict() for u in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@bp.route('/users', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_user():
    """
    POST /api/admin/users
    创建新用户
    请求体：{"username": "xxx", "real_name": "xxx", "email": "xxx", "role": "student", "password": "xxx", "organization_code": "xxx", "organization_type": "college"}
    """
    data = request.get_json()
    if not data:
        return error('无效的请求数据')
    
    # 验证必填字段
    required_fields = ['username', 'real_name', 'role', 'password']
    for field in required_fields:
        if field not in data:
            return error(f'缺少必填字段：{field}')
    
    # 检查用户名是否已存在
    existing = User.query.filter_by(username=data['username']).first()
    if existing:
        return error('用户名已存在')
    
    # 获取角色
    role = Role.query.filter_by(name=data['role']).first()
    if not role:
        return error('角色不存在')
    
    # ===== 安全增强：辅导员和院系管理员必须设置所属组织 =====
    if role.name in ['counselor', 'department']:
        if not data.get('organization_code'):
            return error(f'{role.display_name} 必须设置所属学院')
        if not data.get('organization_type'):
            return error('必须指定组织类型（college/major）')
        if data['organization_type'] not in ['college', 'major']:
            return error('组织类型必须是 college 或 major')
    
    # 创建用户
    user = User(
        username=data['username'],
        real_name=data['real_name'],
        email=data.get('email'),
        phone=data.get('phone'),
        college=data.get('college'),
        major=data.get('major'),
        class_name=data.get('class_name'),
        organization_code=data.get('organization_code'),  # 组织机构代码
        organization_type=data.get('organization_type'),  # 组织类型：college/major
        role_id=role.id
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    # 记录审计日志
    current_user_id = get_jwt_identity()
    AuditLog.create_log(
        user_id=current_user_id,
        action='create_user',
        module='user_management',
        content=f'创建用户：{data["username"]}（角色：{data["role"]}，组织：{data.get("organization_code", "无")}）'
    )
    
    return success(user.to_dict(), '用户创建成功')


@bp.route('/users/<int:user_id>/role', methods=['PUT'])
@jwt_required()
@role_required('admin')
def change_role(user_id):
    """
    PUT /api/admin/users/{user_id}/role
    修改用户角色
    请求体：{"role": "counselor", "organization_code": "xxx", "organization_type": "college"}
    """
    data = request.get_json()
    role_name = data.get('role')

    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')

    if role_name:
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            return error('角色不存在')
        
        # ===== 安全增强：切换到辅导员或管理员角色时必须设置组织 =====
        if role.name in ['counselor', 'department']:
            if not data.get('organization_code'):
                return error(f'{role.display_name} 必须设置所属学院')
            if not data.get('organization_type'):
                return error('必须指定组织类型（college/major）')
            if data['organization_type'] not in ['college', 'major']:
                return error('组织类型必须是 college 或 major')
        
        user.role_id = role.id
    
    # 更新组织架构信息
    if 'organization_code' in data:
        user.organization_code = data['organization_code']
    if 'organization_type' in data:
        user.organization_type = data['organization_type']
    
    db.session.commit()
    return success(user.to_dict(), '用户信息更新成功')


@bp.route('/users/<int:user_id>/toggle', methods=['PUT'])
@jwt_required()
@role_required('admin')
def toggle_user(user_id):
    """
    PUT /api/admin/users/{user_id}/toggle
    启用/禁用用户账号
    """
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')

    user.is_active = not user.is_active
    db.session.commit()

    status = '启用' if user.is_active else '禁用'
    
    # 记录审计日志
    current_user_id = get_jwt_identity()
    AuditLog.create_log(
        user_id=current_user_id,
        action='toggle_user',
        module='user_management',
        content=f'{status}用户：{user.username}'
    )
    
    return success(user.to_dict(), f'账号已{status}')


@bp.route('/export', methods=['GET'])
@jwt_required()
@role_required('admin', 'department')
def export_excel():
    """
    GET /api/admin/export?college=数学与计算机科学学院
    导出就业数据为 Excel
    """
    college = request.args.get('college', None)
    output = ExportService.export_employment_excel(college=college)

    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='就业信息导出.xlsx'
    )


@bp.route('/import/students', methods=['POST'])
@jwt_required()
@role_required('admin', 'department')
def import_students():
    """
    POST /api/admin/import/students
    批量导入学生信息
    请求体：multipart/form-data，字段名：file
    """
    if 'file' not in request.files:
        return error('请上传 Excel 文件')
    
    file = request.files['file']
    if file.filename == '':
        return error('文件名为空')
    
    if not file.filename.endswith('.xlsx'):
        return error('仅支持 Excel 2007+ 格式（.xlsx）')
    
    result = ImportService.import_students_from_excel(file)
    
    if result['success']:
        return success(result, result['message'])
    else:
        return error(result.get('message', '导入失败'))


@bp.route('/import/employment', methods=['POST'])
@jwt_required()
@role_required('admin', 'department')
def import_employment():
    """
    POST /api/admin/import/employment
    批量导入就业数据
    请求体：multipart/form-data，字段名：file
    """
    if 'file' not in request.files:
        return error('请上传 Excel 文件')
    
    file = request.files['file']
    if file.filename == '':
        return error('文件名为空')
    
    if not file.filename.endswith('.xlsx'):
        return error('仅支持 Excel 2007+ 格式（.xlsx）')
    
    result = ImportService.import_employment_data(file)
    
    if result['success']:
        return success(result, result['message'])
    else:
        return error(result.get('message', '导入失败'))


@bp.route('/backup', methods=['GET'])
@jwt_required()
@role_required('admin')
def backup_data():
    """
    GET /api/admin/backup
    备份所有数据为 JSON 文件
    """
    output = BackupService.backup_all_to_json()
    
    return send_file(
        output,
        mimetype='application/json',
        as_attachment=True,
        download_name=f'backup_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.json'
    )


@bp.route('/restore', methods=['POST'])
@jwt_required()
@role_required('admin')
def restore_data():
    """
    POST /api/admin/restore
    从 JSON 备份文件恢复数据
    请求体：multipart/form-data，字段名：file
    """
    if 'file' not in request.files:
        return error('请上传备份文件')
    
    file = request.files['file']
    if file.filename == '':
        return error('文件名为空')
    
    if not file.filename.endswith('.json'):
        return error('仅支持 JSON 格式文件')
    
    result = BackupService.restore_from_json(file)
    
    if result['success']:
        return success(result, result['message'])
    else:
        return error(result.get('message', '恢复失败'))

@bp.route('/logs', methods=['GET'])
@jwt_required()
@role_required('admin')
def operation_logs():
    """
    GET /api/admin/logs?page=1&username=xxx&module=xxx&action=xxx
    获取系统操作日志
    """
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 20, type=int)  # 修复：接收前端传来的 size 参数
    username = request.args.get('username', None)
    module = request.args.get('module', None)
    action = request.args.get('action', None)
    
    query = AuditLog.query
    
    # 根据条件过滤
    if username:
        query = query.filter(AuditLog.username.like(f'%{username}%'))
    if module:
        query = query.filter_by(module=module)
    if action:
        query = query.filter_by(action=action)
    
    pagination = query.order_by(
        AuditLog.created_at.desc()
    ).paginate(page=page, per_page=size, error_out=False)

    return success({
        'items': [log.to_dict() for log in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages
    })


@bp.route('/config', methods=['GET'])
@jwt_required()
@role_required('admin')
def get_config():
    """
    GET /api/admin/config
    获取系统配置
    """
    # 从环境变量加载配置
    load_dotenv()
    
    config_data = {
        'system_name': os.getenv('SYSTEM_NAME', '毕业生就业管理系统'),
        'school_name': os.getenv('SCHOOL_NAME', '楚雄师范学院'),
        'tech_support': os.getenv('TECH_SUPPORT', '信息中心'),
        'ai_api_url': os.getenv('AI_API_URL', ''),
        'ai_api_key': os.getenv('AI_API_KEY', ''),
        'ai_model': os.getenv('AI_MODEL', 'gpt-3.5-turbo')
    }
    
    return success(config_data)


@bp.route('/config', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_config():
    """
    PUT /api/admin/config
    更新系统配置
    请求体：{"system_name": "xxx", "school_name": "xxx", ...}
    """
    data = request.get_json()
    if not data:
        return error('无效的请求数据')
    
    # 更新.env 文件 (使用项目根目录)
    # 从 backend/app/views/admin.py -> ../../../../ 到 PythonProject
    base_dir = os.path.abspath(os.path.dirname(__file__))
    env_file = os.path.normpath(os.path.join(base_dir, '../../../../employment-system/.env'))
    
    # 读取现有配置
    env_data = {}
    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_data[key.strip()] = value.strip()
    
    # 更新配置项
    config_mapping = {
        'system_name': 'SYSTEM_NAME',
        'school_name': 'SCHOOL_NAME',
        'tech_support': 'TECH_SUPPORT',
        'ai_api_url': 'AI_API_URL',
        'ai_api_key': 'AI_API_KEY',
        'ai_model': 'AI_MODEL'
    }
    
    for key, env_key in config_mapping.items():
        if key in data:
            env_data[env_key] = str(data[key])
    
    # 写回.env 文件
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            for key, value in env_data.items():
                f.write(f'{key}={value}\n')
        
        # 记录审计日志
        current_user_id = get_jwt_identity()
        AuditLog.create_log(
            user_id=current_user_id,
            action='update_config',
            module='system',
            content=f'更新系统配置：{list(data.keys())}'
        )
        
        return success(None, '配置保存成功')
    except Exception as e:
        return error(f'保存失败：{str(e)}')


@bp.route('/dictionaries', methods=['GET'])
@jwt_required()
@role_required('admin', 'department')
def list_dictionaries():
    """
    GET /api/admin/dictionaries?type=employ_status&page=1&size=20
    获取数据字典列表
    """
    dict_type = request.args.get('type', None)
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 20, type=int)
    
    query = Dictionary.query
    if dict_type:
        query = query.filter_by(dict_type=dict_type)
    
    pagination = query.order_by(Dictionary.dict_type, Dictionary.sort_order).paginate(
        page=page, per_page=size, error_out=False
    )
    
    return success({
        'items': [d.to_dict() for d in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@bp.route('/dictionaries', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_dictionary():
    """
    POST /api/admin/dictionaries
    创建字典项
    请求体：{"dict_type": "xxx", "dict_key": "xxx", "dict_value": "xxx", "sort_order": 1}
    """
    data = request.get_json()
    if not data:
        return error('无效的请求数据')
    
    # 验证必填字段
    required_fields = ['dict_type', 'dict_key', 'dict_value']
    for field in required_fields:
        if field not in data:
            return error(f'缺少必填字段：{field}')
    
    # 检查是否已存在
    existing = Dictionary.query.filter_by(
        dict_type=data['dict_type'],
        dict_key=data['dict_key']
    ).first()
    
    if existing:
        return error('该字典项已存在')
    
    dictionary = Dictionary(
        dict_type=data['dict_type'],
        dict_key=data['dict_key'],
        dict_value=data['dict_value'],
        sort_order=data.get('sort_order', 0)
    )
    
    db.session.add(dictionary)
    db.session.commit()
    
    return success(dictionary.to_dict(), '字典项创建成功')


@bp.route('/dictionaries/<int:dict_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_dictionary(dict_id):
    """
    PUT /api/admin/dictionaries/{dict_id}
    更新字典项
    请求体：{"dict_key": "xxx", "dict_value": "xxx", "sort_order": 1}
    """
    dictionary = Dictionary.query.get(dict_id)
    if not dictionary:
        return error('字典项不存在')
    
    data = request.get_json()
    if not data:
        return error('无效的请求数据')
    
    # 更新字段
    if 'dict_key' in data:
        dictionary.dict_key = data['dict_key']
    if 'dict_value' in data:
        dictionary.dict_value = data['dict_value']
    if 'sort_order' in data:
        dictionary.sort_order = data['sort_order']
    
    db.session.commit()
    
    return success(dictionary.to_dict(), '字典项更新成功')


@bp.route('/dictionaries/<int:dict_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_dictionary(dict_id):
    """
    DELETE /api/admin/dictionaries/{dict_id}
    删除字典项
    """
    dictionary = Dictionary.query.get(dict_id)
    if not dictionary:
        return error('字典项不存在')
    
    db.session.delete(dictionary)
    db.session.commit()
    
    return success(None, '字典项删除成功')
