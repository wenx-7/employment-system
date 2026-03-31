"""
===================================================
测试数据脚本：验证组织架构权限隔离
---------------------------------------------------
作用：创建不同学院的辅导员和管理员，测试权限隔离
使用：python test_organization_permission.py
===================================================
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from app.extensions import db
from app.models.user import User, Role
from app.models.student import EmploymentInfo

def create_test_data():
    """创建测试数据"""
    app = create_app()
    
    with app.app_context():
        print('===== 开始创建测试数据 =====\n')
        
        # 1. 创建两个学院的角色
        counselor_role = Role.query.filter_by(name='counselor').first()
        department_role = Role.query.filter_by(name='department').first()
        student_role = Role.query.filter_by(name='student').first()
        
        if not all([counselor_role, department_role, student_role]):
            print('❌ 角色未初始化，请先运行种子数据初始化')
            return
        
        # 2. 创建数学与计算机科学学院的辅导员和管理员
        college1 = '数学与计算机科学学院'
        college2 = '教育学院'
        
        # 数科学院辅导员
        if not User.query.filter_by(username='counselor_cs').first():
            counselor_cs = User(
                username='counselor_cs',
                real_name='李辅导员（数科）',
                college=college1,
                organization_code=college1,
                organization_type='college',
                role_id=counselor_role.id
            )
            counselor_cs.set_password('123456')
            db.session.add(counselor_cs)
            print(f'✓ 创建数科学院辅导员：counselor_cs')
        else:
            print('⚠ 数科学院辅导员已存在')
        
        # 数科学院管理员
        if not User.query.filter_by(username='dept_cs').first():
            dept_cs = User(
                username='dept_cs',
                real_name='王管理员（数科）',
                college=college1,
                organization_code=college1,
                organization_type='college',
                role_id=department_role.id
            )
            dept_cs.set_password('123456')
            db.session.add(dept_cs)
            print(f'✓ 创建数科学院管理员：dept_cs')
        else:
            print('⚠ 数科学院管理员已存在')
        
        # 教育学院辅导员
        if not User.query.filter_by(username='counselor_edu').first():
            counselor_edu = User(
                username='counselor_edu',
                real_name='张辅导员（教育）',
                college=college2,
                organization_code=college2,
                organization_type='college',
                role_id=counselor_role.id
            )
            counselor_edu.set_password('123456')
            db.session.add(counselor_edu)
            print(f'✓ 创建教育学院辅导员：counselor_edu')
        else:
            print('⚠ 教育学院辅导员已存在')
        
        # 教育学院管理员
        if not User.query.filter_by(username='dept_edu').first():
            dept_edu = User(
                username='dept_edu',
                real_name='赵管理员（教育）',
                college=college2,
                organization_code=college2,
                organization_type='college',
                role_id=department_role.id
            )
            dept_edu.set_password('123456')
            db.session.add(dept_edu)
            print(f'✓ 创建教育学院管理员：dept_edu')
        else:
            print('⚠ 教育学院管理员已存在')
        
        # 3. 创建两个学院的学生
        for i in range(1, 4):
            if not User.query.filter_by(username=f'student_cs_{i}').first():
                student_cs = User(
                    username=f'student_cs_{i}',
                    real_name=f'数科学生{i}',
                    college=college1,
                    major='计算机科学与技术',
                    class_name=f'2020 级计算机{i}班',
                    role_id=student_role.id
                )
                student_cs.set_password('123456')
                db.session.add(student_cs)
                db.session.flush()  # 先获取 ID
                
                # 创建就业信息（待审核状态）
                emp_info = EmploymentInfo(
                    user_id=student_cs.id,
                    student_id=student_cs.username,
                    name=student_cs.real_name,
                    gender='男',
                    college=college1,
                    major='计算机科学与技术',
                    class_name=student_cs.class_name,
                    graduation_year=2024,
                    employ_status='已就业',
                    company_name=f'科技公司{i}',
                    industry='IT 互联网',
                    job_title='开发工程师',
                    province='云南省',
                    city='昆明市',
                    salary_range='6K-10K',
                    audit_status='submitted'
                )
                db.session.add(emp_info)
                print(f'✓ 创建数科学院学生：student_cs_{i} (待审核)')
        
        for i in range(1, 4):
            if not User.query.filter_by(username=f'student_edu_{i}').first():
                student_edu = User(
                    username=f'student_edu_{i}',
                    real_name=f'教育学生{i}',
                    college=college2,
                    major='教育学',
                    class_name=f'2020 级教育{i}班',
                    role_id=student_role.id
                )
                student_edu.set_password('123456')
                db.session.add(student_edu)
                db.session.flush()  # 先获取 ID
                
                # 创建就业信息（待审核状态）
                emp_info = EmploymentInfo(
                    user_id=student_edu.id,
                    student_id=student_edu.username,
                    name=student_edu.real_name,
                    gender='女',
                    college=college2,
                    major='教育学',
                    class_name=student_edu.class_name,
                    graduation_year=2024,
                    employ_status='已就业',
                    company_name=f'学校{i}',
                    industry='教育',
                    job_title='教师',
                    province='云南省',
                    city='大理市',
                    salary_range='4K-6K',
                    audit_status='submitted'
                )
                db.session.add(emp_info)
                print(f'✓ 创建教育学院学生：student_edu_{i} (待审核)')
        
        db.session.commit()
        print('\n✅ 测试数据创建完成！')
        print('\n===== 测试账号列表 =====')
        print(f'数科学院辅导员：counselor_cs / 123456')
        print(f'数科学院管理员：dept_cs / 123456')
        print(f'教育学院辅导员：counselor_edu / 123456')
        print(f'教育学院管理员：dept_edu / 123456')
        print(f'数科学院学生：student_cs_1~3 / 123456')
        print(f'教育学院学生：student_edu_1~3 / 123456')

if __name__ == '__main__':
    create_test_data()
