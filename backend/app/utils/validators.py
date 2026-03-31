"""
===================================================
数据验证工具
---------------------------------------------------
作用：提供数据校验功能，确保数据完整性
实现：多种验证规则
调用：被导入服务和表单提交时调用
===================================================
"""
import re


class DataValidator:
    """数据验证器"""
    
    # 验证规则
    RULES = {
        'phone': r'^1[3-9]\d{9}$',  # 手机号
        'email': r'^[\w\.-]+@[\w\.-]+\.\w+$',  # 邮箱
        'student_id': r'^\d{6,12}$',  # 学号（6-12 位数字）
        'id_card': r'^\d{17}[\dXx]$|^\d{15}$',  # 身份证号
        'year': r'^\d{4}$',  # 年份
    }
    
    @classmethod
    def validate(cls, field, value, rule_name):
        """
        通用验证方法
        
        参数：
          - field: 字段名
          - value: 字段值
          - rule_name: 验证规则名称
        
        返回：
          - (is_valid, error_message)
        """
        if value is None or value == '':
            return False, f'{field} 不能为空'
        
        rule = cls.RULES.get(rule_name)
        if not rule:
            return True, None  # 未知规则默认通过
        
        if not re.match(rule, str(value)):
            return False, f'{field} 格式不正确'
        
        return True, None
    
    @classmethod
    def validate_phone(cls, phone):
        """验证手机号"""
        return cls.validate('手机号', phone, 'phone')
    
    @classmethod
    def validate_email(cls, email):
        """验证邮箱"""
        return cls.validate('邮箱', email, 'email')
    
    @classmethod
    def validate_student_id(cls, student_id):
        """验证学号"""
        return cls.validate('学号', student_id, 'student_id')
    
    @classmethod
    def validate_year(cls, year):
        """验证年份"""
        return cls.validate('年份', year, 'year')
    
    @staticmethod
    def validate_employment_data(data):
        """
        验证就业数据完整性
        
        参数：
          - data: 就业信息字典
        
        返回：
          - (is_valid, errors: 错误列表)
        """
        errors = []
        
        # 必填字段检查
        required_fields = {
            'student_id': '学号',
            'name': '姓名',
            'employ_status': '就业状态'
        }
        
        for field, field_name in required_fields.items():
            if field not in data or not data[field]:
                errors.append(f'{field_name} 为必填项')
        
        # 手机号验证
        if 'phone' in data and data['phone']:
            valid, msg = DataValidator.validate_phone(data['phone'])
            if not valid:
                errors.append(msg)
        
        # 邮箱验证
        if 'email' in data and data['email']:
            valid, msg = DataValidator.validate_email(data['email'])
            if not valid:
                errors.append(msg)
        
        # 毕业年份验证
        if 'graduation_year' in data and data['graduation_year']:
            valid, msg = DataValidator.validate_year(data['graduation_year'])
            if not valid:
                errors.append(msg)
            else:
                # 检查年份范围
                year = int(data['graduation_year'])
                current_year = 2024  # 可以改为动态获取
                if year < 2000 or year > current_year + 2:
                    errors.append('毕业年份必须在合理范围内')
        
        # 薪资范围验证（如果已就业）
        if data.get('employ_status') == '已就业':
            if 'salary_range' not in data or not data['salary_range']:
                errors.append('已就业学生必须填写薪资范围')
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_import_data(df, required_columns):
        """
        验证导入数据
        
        参数：
          - df: pandas DataFrame
          - required_columns: 必填列名列表
        
        返回：
          - (is_valid, errors: 错误列表)
        """
        errors = []
        
        # 检查必填列
        for col in required_columns:
            if col not in df.columns:
                errors.append(f'Excel 文件缺少必要列：{col}')
        
        if errors:
            return False, errors
        
        # 逐行验证
        for idx, row in df.iterrows():
            row_errors = []
            
            # 学号验证
            if '学号' in row and not pd.isna(row['学号']):
                valid, msg = DataValidator.validate_student_id(str(row['学号']))
                if not valid:
                    row_errors.append(f'第{idx+1}行：{msg}')
            
            # 手机号验证
            if '联系电话' in row and not pd.isna(row['联系电话']):
                valid, msg = DataValidator.validate_phone(str(row['联系电话']))
                if not valid:
                    row_errors.append(f'第{idx+1}行：{msg}')
            
            # 邮箱验证
            if '邮箱' in row and not pd.isna(row['邮箱']):
                valid, msg = DataValidator.validate_email(str(row['邮箱']))
                if not valid:
                    row_errors.append(f'第{idx+1}行：{msg}')
            
            # 毕业年份验证
            if '毕业年份' in row and not pd.isna(row['毕业年份']):
                valid, msg = DataValidator.validate_year(str(row['毕业年份']))
                if not valid:
                    row_errors.append(f'第{idx+1}行：{msg}')
            
            errors.extend(row_errors)
        
        return len(errors) == 0, errors


# 导入 pandas
import pandas as pd
