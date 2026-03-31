"""
===================================================
数据备份与恢复服务
---------------------------------------------------
作用：支持数据库备份和恢复功能
实现：导出为 SQL 文件或 JSON 文件
调用：被 views/admin.py 调用
===================================================
"""
import json
import io
from datetime import datetime
from app.extensions import db
from app.models.user import User, Role
from app.models.student import EmploymentInfo
from app.models.audit_log import AuditLog
from app.models.dictionary import Dictionary


class BackupService:
    
    @staticmethod
    def backup_all_to_json():
        """
        备份所有数据为 JSON 格式
        
        返回：
          - BytesIO 对象，包含 JSON 数据
        """
        backup_data = {
            'backup_time': datetime.utcnow().isoformat(),
            'version': '1.0',
            'data': {}
        }
        
        # 备份角色
        backup_data['data']['roles'] = [
            {
                'name': role.name,
                'display_name': role.display_name,
                'description': role.description
            }
            for role in Role.query.all()
        ]
        
        # 备份用户（不含密码）
        backup_data['data']['users'] = [
            {
                'username': user.username,
                'real_name': user.real_name,
                'gender': user.gender if hasattr(user, 'gender') else '',
                'college': user.college,
                'major': user.major,
                'class_name': user.class_name,
                'graduation_year': user.graduation_year if hasattr(user, 'graduation_year') else None,
                'phone': user.phone,
                'email': user.email,
                'role_name': user.role.name,
                'is_active': user.is_active
            }
            for user in User.query.all()
        ]
        
        # 备份数据字典
        backup_data['data']['dictionaries'] = [
            {
                'dict_type': d.dict_type,
                'dict_key': d.dict_key,
                'dict_value': d.dict_value,
                'sort_order': d.sort_order,
                'is_active': d.is_active
            }
            for d in Dictionary.query.all()
        ]
        
        # 备份就业信息
        backup_data['data']['employment'] = [
            {
                'student_id': info.student_id,
                'name': info.name,
                'gender': info.gender,
                'college': info.college,
                'major': info.major,
                'class_name': info.class_name,
                'graduation_year': info.graduation_year,
                'employ_status': info.employ_status,
                'company_name': info.company_name,
                'company_type': info.company_type,
                'industry': info.industry,
                'job_title': info.job_title,
                'province': info.province,
                'city': info.city,
                'salary_range': info.salary_range,
                'is_major_matched': info.is_major_matched,
                'further_education': info.further_education,
                'other_description': info.other_description,
                'audit_status': info.audit_status,
                'audit_comment': info.audit_comment,
                'submitted_at': info.submitted_at.isoformat() if info.submitted_at else None
            }
            for info in EmploymentInfo.query.all()
        ]
        
        # 导出为 JSON
        output = io.BytesIO()
        json_str = json.dumps(backup_data, ensure_ascii=False, indent=2)
        output.write(json_str.encode('utf-8'))
        output.seek(0)
        
        return output
    
    @staticmethod
    def restore_from_json(file_storage):
        """
        从 JSON 文件恢复数据
        
        参数：
          - file_storage: Werkzeug FileStorage 对象（JSON 备份文件）
        
        返回：
          - {'success': True/False, 'message': 消息}
        """
        try:
            # 读取 JSON 文件
            import json
            data = json.load(file_storage)
            
            if 'data' not in data:
                return {'success': False, 'message': '无效的备份文件格式'}
            
            # 恢复数据（先清空现有数据）
            # 注意：生产环境需要谨慎使用
            db.session.query(AuditLog).delete()
            db.session.query(EmploymentInfo).delete()
            db.session.query(Dictionary).delete()
            db.session.query(User).delete()
            db.session.query(Role).delete()
            db.session.commit()
            
            # 恢复角色
            for role_data in data['data'].get('roles', []):
                role = Role(**role_data)
                db.session.add(role)
            db.session.commit()
            
            # 获取角色映射
            role_map = {r.name: r.id for r in Role.query.all()}
            
            # 恢复用户
            for user_data in data['data'].get('users', []):
                role_name = user_data.pop('role_name', 'student')
                user = User(
                    **user_data,
                    role_id=role_map.get(role_name, role_map.get('student'))
                )
                # 设置默认密码
                user.set_password('123456')
                db.session.add(user)
            db.session.commit()
            
            # 恢复数据字典
            for dict_data in data['data'].get('dictionaries', []):
                dictionary = Dictionary(**dict_data)
                db.session.add(dictionary)
            db.session.commit()
            
            # 恢复就业信息
            for emp_data in data['data'].get('employment', []):
                # 查找对应的用户
                user = User.query.filter_by(username=emp_data['student_id']).first()
                if user:
                    emp_data['user_id'] = user.id
                    submitted_at = emp_data.pop('submitted_at', None)
                    if submitted_at:
                        emp_data['submitted_at'] = datetime.fromisoformat(submitted_at)
                    
                    info = EmploymentInfo(**emp_data)
                    db.session.add(info)
            db.session.commit()
            
            return {
                'success': True,
                'message': '数据恢复成功'
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'恢复失败：{str(e)}'
            }
