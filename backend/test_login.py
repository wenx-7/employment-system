from app import create_app
from app.services.auth_service import AuthService

app = create_app()

with app.app_context():
    # 测试登录
    print('测试 counselor_cs 登录...')
    result, error = AuthService.login('counselor_cs', '123456')
    
    if result:
        print('✓ 登录成功！')
        print(f'  Token: {result["token"][:50]}...')
        print(f'  用户：{result["user"]["real_name"]}')
        print(f'  角色：{result["user"]["role"]}')
        print(f'  所属学院：{result["user"]["college"]}')
        print(f'  组织代码：{result["user"]["organization_code"]}')
    else:
        print(f'✗ 登录失败：{error}')
    
    # 测试 admin 登录
    print('\n测试 admin 登录...')
    result, error = AuthService.login('admin', 'admin123')
    
    if result:
        print('✓ 登录成功！')
        print(f'  Token: {result["token"][:50]}...')
        print(f'  用户：{result["user"]["real_name"]}')
    else:
        print(f'✗ 登录失败：{error}')
