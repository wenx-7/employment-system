"""
===================================================
系统环境检查脚本
---------------------------------------------------
作用：检查所有依赖是否就绪，确保系统可以正常运行
===================================================
"""
import sys
import importlib
from pathlib import Path

def check_python_version():
    """检查 Python 版本"""
    print(f"✓ Python 版本：{sys.version}")
    if sys.version_info < (3, 8):
        print("✗ Python 版本过低，需要 3.8+")
        return False
    return True

def check_packages():
    """检查必需的 Python 包"""
    packages = [
        'flask',
        'flask_sqlalchemy',
        'flask_jwt_extended',
        'flask_cors',
        'flask_migrate',
        'pymysql',
        'cryptography',
        'pandas',
        'openpyxl',
        'requests',
        'dotenv'
    ]
    
    all_ok = True
    for package in packages:
        try:
            importlib.import_module(package)
            print(f"✓ {package} 已安装")
        except ImportError:
            print(f"✗ {package} 未安装")
            all_ok = False
    
    return all_ok

def check_mysql_connection():
    """检查 MySQL 连接"""
    try:
        import pymysql
        from dotenv import load_dotenv
        import os
        
        # 加载环境变量
        env_path = Path(__file__).parent / '.env'
        if env_path.exists():
            load_dotenv(env_path)
        
        host = os.getenv('MYSQL_HOST', 'localhost')
        port = int(os.getenv('MYSQL_PORT', '3306'))
        user = os.getenv('MYSQL_USER', 'root')
        password = os.getenv('MYSQL_PASSWORD', '')
        database = os.getenv('MYSQL_DATABASE', 'employment_db')
        
        # 尝试连接
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4'
        )
        conn.close()
        print(f"✓ MySQL 连接成功：{host}:{port}/{database}")
        return True
    except Exception as e:
        print(f"✗ MySQL 连接失败：{str(e)}")
        print("  请确保:")
        print("  1. MySQL 服务已启动")
        print("  2. 数据库 employment_db 已创建")
        print("  3. backend/.env 中的数据库配置正确")
        return False

def check_project_structure():
    """检查项目结构"""
    required_files = [
        'app/__init__.py',
        'app/models/__init__.py',
        'app/services/__init__.py',
        'app/views/__init__.py',
        'wsgi.py',
        'config.py',
        '.env'
    ]
    
    all_ok = True
    for file in required_files:
        path = Path(__file__).parent / file
        if path.exists():
            print(f"✓ {file} 存在")
        else:
            print(f"✗ {file} 不存在")
            all_ok = False
    
    return all_ok

def main():
    """主函数"""
    print("=" * 60)
    print("毕业生就业管理系统 - 环境检查")
    print("=" * 60)
    print()
    
    checks = []
    
    # 1. Python 版本
    print("[1] 检查 Python 版本...")
    checks.append(check_python_version())
    print()
    
    # 2. Python 包
    print("[2] 检查 Python 包...")
    checks.append(check_packages())
    print()
    
    # 3. MySQL 连接
    print("[3] 检查 MySQL 连接...")
    checks.append(check_mysql_connection())
    print()
    
    # 4. 项目结构
    print("[4] 检查项目结构...")
    checks.append(check_project_structure())
    print()
    
    # 总结
    print("=" * 60)
    if all(checks):
        print("✅ 所有检查通过！系统已准备就绪。")
        print()
        print("下一步:")
        print("1. 启动后端：python wsgi.py")
        print("2. 安装前端依赖：cd frontend && npm install")
        print("3. 启动前端：npm run dev")
    else:
        print("❌ 部分检查未通过，请根据上述提示进行修复。")
    print("=" * 60)

if __name__ == '__main__':
    main()
