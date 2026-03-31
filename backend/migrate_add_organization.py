"""
===================================================
数据库迁移脚本：添加组织架构字段
---------------------------------------------------
作用：为 users 表添加 organization_code 和 organization_type 字段
使用：python migrate_add_organization.py
===================================================
"""
import sys
import os
from sqlalchemy import text

def migrate():
    """执行数据库迁移"""
    # 直接操作数据库，不通过 app 初始化
    from sqlalchemy import create_engine, inspect, text
    
    # 从配置文件读取数据库 URI
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'employment.db')
    db_uri = f'sqlite:///{db_path}'
    
    engine = create_engine(db_uri)
    
    try:
        # 检查字段是否已存在
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns('users')]
        
        if 'organization_code' not in columns:
            print('✓ 添加 organization_code 字段...')
            with engine.connect() as conn:
                conn.execute(text(
                    'ALTER TABLE users ADD COLUMN organization_code VARCHAR(50)'
                ))
                conn.commit()
            print('  → organization_code 字段添加成功')
        else:
            print('⚠ organization_code 字段已存在，跳过')
        
        if 'organization_type' not in columns:
            print('✓ 添加 organization_type 字段...')
            with engine.connect() as conn:
                conn.execute(text(
                    'ALTER TABLE users ADD COLUMN organization_type VARCHAR(20)'
                ))
                conn.commit()
            print('  → organization_type 字段添加成功')
        else:
            print('⚠ organization_type 字段已存在，跳过')
        
        print('\n✅ 数据库迁移完成！')
        
    except Exception as e:
        print(f'\n❌ 迁移失败：{str(e)}')
        raise

if __name__ == '__main__':
    migrate()
