"""
===================================================
批量导入服务
---------------------------------------------------
作用：支持从 Excel 批量导入学生信息
实现：读取 Excel 文件，解析数据，批量写入数据库
调用：被 views/student.py 调用
===================================================
"""
import pandas as pd
import io
from datetime import datetime
from app.extensions import db
from app.models.user import User, Role
from werkzeug.security import generate_password_hash
from app.utils.validators import DataValidator


class ImportService:
    
    @staticmethod
    def import_students_from_excel(file_storage, college=None):
        """
        从 Excel 文件批量导入学生信息
        
        参数：
          - file_storage: Werkzeug FileStorage 对象（上传的 Excel 文件）
          - college: 所属学院（可选，如果 Excel 中没有学院列则使用此值）
        
        返回：
          - {'success': True, 'count': 导入数量，'errors': 错误列表}
        """
        errors = []
        success_count = 0
        
        try:
            # 读取 Excel 文件
            df = pd.read_excel(file_storage, engine='openpyxl')
            
            # 必要的列
            required_columns = ['学号', '姓名']
            for col in required_columns:
                if col not in df.columns:
                    return {
                        'success': False,
                        'message': f'Excel 文件缺少必要列：{col}'
                    }
            
            # 验证数据
            valid, errors_list = DataValidator.validate_import_data(
                df, 
                required_columns=['学号', '姓名']
            )
            if not valid:
                return {
                    'success': False,
                    'message': '数据验证失败',
                    'errors': errors_list
                }
            
            # 获取学生角色 ID
            student_role = Role.query.filter_by(name='student').first()
            if not student_role:
                return {
                    'success': False,
                    'message': '系统角色未初始化'
                }
            
            # 逐行处理数据
            for idx, row in df.iterrows():
                try:
                    # 跳过空行
                    if pd.isna(row.get('学号')) or pd.isna(row.get('姓名')):
                        continue
                    
                    # 检查学号是否已存在
                    existing_user = User.query.filter_by(
                        username=str(row['学号'])
                    ).first()
                    
                    if existing_user:
                        errors.append(f"第{idx+1}行：学号 {row['学号']} 已存在")
                        continue
                    
                    # 创建用户对象
                    user = User(
                        username=str(row['学号']),
                        real_name=str(row['姓名']),
                        gender=str(row.get('性别', '男')),
                        college=college or str(row.get('学院', '')),
                        major=str(row.get('专业', '')),
                        class_name=str(row.get('班级', '')),
                        graduation_year=int(row['毕业年份']) if '毕业年份' in row and not pd.isna(row['毕业年份']) else datetime.now().year,
                        phone=str(row.get('联系电话', '')),
                        email=str(row.get('邮箱', '')),
                        role_id=student_role.id,
                        is_active=True
                    )
                    
                    # 设置默认密码（学号后 6 位或默认密码）
                    default_password = str(row['学号'])[-6:] if len(str(row['学号'])) >= 6 else '123456'
                    user.set_password(default_password)
                    
                    db.session.add(user)
                    success_count += 1
                    
                except Exception as e:
                    errors.append(f"第{idx+1}行：{str(e)}")
            
            # 统一提交
            db.session.commit()
            
            return {
                'success': True,
                'count': success_count,
                'errors': errors,
                'message': f'成功导入 {success_count} 条记录'
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'导入失败：{str(e)}'
            }
    
    @staticmethod
    def import_employment_data(file_storage):
        """
        批量导入就业数据（用于初始化或批量更新）
        
        参数：
          - file_storage: Werkzeug FileStorage 对象
        
        返回：
          - {'success': True/False, 'count': 导入数量，'errors': 错误列表}
        """
        errors = []
        success_count = 0
        
        try:
            df = pd.read_excel(file_storage, engine='openpyxl')
            
            # 必要的列
            required_columns = ['学号', '姓名', '就业状态']
            for col in required_columns:
                if col not in df.columns:
                    return {
                        'success': False,
                        'message': f'Excel 文件缺少必要列：{col}'
                    }
            
            from app.models.student import EmploymentInfo
            
            # 逐行处理
            for idx, row in df.iterrows():
                try:
                    if pd.isna(row.get('学号')) or pd.isna(row.get('姓名')):
                        continue
                    
                    # 查找学生用户
                    user = User.query.filter_by(username=str(row['学号'])).first()
                    if not user:
                        errors.append(f"第{idx+1}行：学号 {row['学号']} 不存在")
                        continue
                    
                    # 检查是否已有就业信息
                    existing_info = EmploymentInfo.query.filter_by(
                        user_id=user.id
                    ).first()
                    
                    if existing_info:
                        errors.append(f"第{idx+1}行：学号 {row['学号']} 已有就业信息")
                        continue
                    
                    # 创建就业信息
                    info = EmploymentInfo(
                        user_id=user.id,
                        student_id=str(row['学号']),
                        name=str(row['姓名']),
                        gender=str(row.get('性别', '男')),
                        college=str(row.get('学院', '')),
                        major=str(row.get('专业', '')),
                        class_name=str(row.get('班级', '')),
                        graduation_year=int(row['毕业年份']) if '毕业年份' in row and not pd.isna(row['毕业年份']) else datetime.now().year,
                        employ_status=str(row['就业状态']),
                        company_name=str(row.get('就业单位', '')),
                        company_type=str(row.get('单位性质', '')),
                        industry=str(row.get('所属行业', '')),
                        job_title=str(row.get('职位', '')),
                        province=str(row.get('就业省份', '')),
                        city=str(row.get('就业城市', '')),
                        salary_range=str(row.get('薪资区间', '')),
                        is_major_matched=str(row.get('专业对口', '是')) == '是',
                        audit_status='draft',
                        further_education=str(row.get('升学院校', '')) if row.get('升学') else None,
                        other_description=str(row.get('其他说明', ''))
                    )
                    
                    db.session.add(info)
                    success_count += 1
                    
                except Exception as e:
                    errors.append(f"第{idx+1}行：{str(e)}")
            
            db.session.commit()
            
            return {
                'success': True,
                'count': success_count,
                'errors': errors,
                'message': f'成功导入 {success_count} 条就业记录'
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'导入失败：{str(e)}'
            }
