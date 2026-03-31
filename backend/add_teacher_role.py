"""
添加教师角色测试数据
用于测试新增的 teacher 角色
"""
import sys
import os

# 添加父目录到路径以便导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.extensions import db
from app.models.user import Role, User

def add_teacher_role():
    """添加教师角色和测试账号"""
    app = create_app()
    
    with app.app_context():
        # 检查是否已存在 teacher 角色
        teacher_role = Role.query.filter_by(name='teacher').first()
        
        if not teacher_role:
            print("创建教师角色...")
            teacher_role = Role(
                name='teacher',
                display_name='教师（就业办）',
                description='查看各学院就业率对比，全校统计数据'
            )
            db.session.add(teacher_role)
            db.session.commit()
            print("✓ 教师角色创建成功")
        else:
            print("✓ 教师角色已存在")
        
        # 检查是否已存在教师账号
        teacher_user = User.query.filter_by(username='teacher001').first()
        
        if not teacher_user:
            print("创建教师测试账号...")
            teacher_user = User(
                username='teacher001',
                real_name='赵老师（就业办）',
                college='就业指导中心',
                role_id=teacher_role.id
            )
            teacher_user.set_password('123456')
            db.session.add(teacher_user)
            db.session.commit()
            print("✓ 教师账号创建成功 (username: teacher001, password: 123456)")
        else:
            print("✓ 教师账号已存在")
            # 更新现有账号的角色为教师
            if teacher_user.role.name != 'teacher':
                print(f"  更新 {teacher_user.username} 的角色为教师...")
                teacher_user.role_id = teacher_role.id
                teacher_user.college = '就业指导中心'
                teacher_user.real_name = '赵老师（就业办）'
                db.session.commit()
                print("  ✓ 角色更新成功")
        
        # 显示所有角色
        print("\n=== 系统角色列表 ===")
        roles = Role.query.all()
        for role in roles:
            print(f"  - {role.name}: {role.display_name}")
        
        print("\n=== 测试账号列表 ===")
        users = User.query.filter(User.username.in_(['admin', 'student', 'counselor', 'department', 'teacher001'])).all()
        for user in users:
            print(f"  - {user.username} ({user.real_name}) - {user.role.display_name if user.role else 'No Role'}")

if __name__ == '__main__':
    add_teacher_role()
