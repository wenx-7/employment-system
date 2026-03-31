"""
添加测试账号脚本
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import create_app
from app.extensions import db
from app.models import User, Role

app = create_app()

with app.app_context():
    # 先获取所有角色
    admin_role = Role.query.filter_by(name='admin').first()
    student_role = Role.query.filter_by(name='student').first()
    teacher_role = Role.query.filter_by(name='teacher').first()
    jiuye_role = Role.query.filter_by(name='jiuye').first()
    
    print('🗑️  清理旧测试账号...')
    # 清理测试账号
    test_usernames = ['admin', '2020001', '2020002', 'teacher001', 'jiuye']
    for username in test_usernames:
        user = User.query.filter_by(username=username).first()
        if user:
            db.session.delete(user)
    db.session.commit()
    
    # 创建测试账号
    test_users = [
        # 管理员
        User(
            username='admin',
            real_name='系统管理员',
            role_id=admin_role.id if admin_role else 1,
            phone='13800138000',
            email='admin@cxnu.edu.cn',
            is_active=True
        ),
        # 学生账号
        User(
            username='2020001',
            real_name='张三',
            role_id=student_role.id if student_role else 2,
            college='数学与计算机科学学院',
            major='计算机科学与技术',
            class_name='2020 级 1 班',
            phone='13800138001',
            email='2020001@cxnu.edu.cn',
            is_active=True
        ),
        User(
            username='2020002',
            real_name='李四',
            role_id=student_role.id if student_role else 2,
            college='经济与管理学院',
            major='工商管理',
            class_name='2020 级 2 班',
            phone='13800138002',
            email='2020002@cxnu.edu.cn',
            is_active=True
        ),
        # 教师账号
        User(
            username='teacher001',
            real_name='王老师',
            role_id=teacher_role.id if teacher_role else 3,
            college='数学与计算机科学学院',
            phone='13800138003',
            email='teacher001@cxnu.edu.cn',
            is_active=True
        ),
        # 就业办账号
        User(
            username='jiuye',
            real_name='就业办老师',
            role_id=jiuye_role.id if jiuye_role else 4,
            phone='13800138004',
            email='jiuye@cxnu.edu.cn',
            is_active=True
        )
    ]
    
    # 设置密码
    passwords = {
        'admin': 'admin123',
        '2020001': '123456',
        '2020002': '123456',
        'teacher001': '123456',
        'jiuye': 'jiuye123'
    }
    
    for user in test_users:
        user.set_password(passwords[user.username])
        db.session.add(user)
    
    db.session.commit()
    
    print('✅ 成功创建测试账号:')
    print()
    for user in test_users:
        print(f'  账号：{user.username:15} 姓名：{user.real_name:10} 密码：{passwords[user.username]}')
    print()
    print('📝 提示：所有账号密码已设置为简单密码，生产环境请修改为强密码！')
