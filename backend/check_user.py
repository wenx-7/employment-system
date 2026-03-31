from app import create_app
from app.models.user import User

app = create_app()

with app.app_context():
    # 检查 counselor_cs 用户
    user = User.query.filter_by(username='counselor_cs').first()
    if user:
        print(f'✓ 找到用户：{user.username}')
        print(f'  真实姓名：{user.real_name}')
        print(f'  角色 ID: {user.role_id}')
        print(f'  所属学院：{user.college}')
        print(f'  组织代码：{user.organization_code}')
        print(f'  密码哈希：{user.password_hash[:20]}...')
        print(f'  账号状态：{"启用" if user.is_active else "禁用"}')
    else:
        print('✗ 未找到用户 counselor_cs')
    
    # 检查 admin 用户
    admin = User.query.filter_by(username='admin').first()
    if admin:
        print(f'\n✓ 找到管理员：{admin.username}')
        print(f'  真实姓名：{admin.real_name}')
        print(f'  角色 ID: {admin.role_id}')
        print(f'  密码哈希：{admin.password_hash[:20]}...')
