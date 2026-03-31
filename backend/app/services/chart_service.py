"""
===================================================
图表统计业务服务
---------------------------------------------------
作用：为 ECharts 大屏提供多维度就业统计数据
实现：SQL 聚合查询 + Python 数据处理
调用：被 views/chart.py调用，前端 Dashboard.vue 消费
===================================================
统计维度（对应效果图中的各面板）：
  1. 省份分布（中国地图热力图）
  2. 行业分布（柱状图）
  3.薪资区间（饼图/环形图）
  4. 就业率（仪表盘）
  5. 签约情况（统计卡片）
  6. 就业趋势（折线图）
  7. 专业匹配度（统计数据）
===================================================
"""
from app.extensions import db
from app.models.student import EmploymentInfo
from app.models.user import User
from sqlalchemy import func


class ChartService:

    @staticmethod
    def get_overview():
        """
        总览数据（首屏数据卡片）
        返回：总人数、已就业、待就业、就业率、平均薪资段等
        """
        total = EmploymentInfo.query.filter_by(
            audit_status='approved').count()
        employed = EmploymentInfo.query.filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业'
        ).count()
        studying = EmploymentInfo.query.filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '升学'
        ).count()

        employment_rate = round(
            (employed + studying) / total * 100, 2
        ) if total > 0 else 0

        return {
            'total_graduates': total,
            'employed_count': employed,
            'studying_count': studying,
            'pending_count': total - employed - studying,
            'employment_rate': employment_rate,
            'signed_count': employed,
            'unsigned_count': total - employed - studying,
        }

    @staticmethod
    def get_province_distribution():
        """
        省份就业分布（中国地图数据）
        返回格式：[{"name": "云南", "value": 985}, ...]
        """
        results = db.session.query(
            EmploymentInfo.province,
            func.count(EmploymentInfo.id)
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.province.isnot(None),
            EmploymentInfo.province != ''
        ).group_by(EmploymentInfo.province).all()

        # 过滤掉空值并返回标准格式
        return [{'name': r[0], 'value': int(r[1])} for r in results if r[0]]

    @staticmethod
    def get_industry_distribution():
        """
        行业分布（柱状图数据）
        返回格式：[{"name": "IT 互联网", "value": 280}, ...]
        """
        results = db.session.query(
            EmploymentInfo.industry,
            func.count(EmploymentInfo.id)
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.industry.isnot(None)
        ).group_by(EmploymentInfo.industry).order_by(func.count(EmploymentInfo.id).desc()).all()

        return [{'name': r[0], 'value': r[1]} for r in results]

    @staticmethod
    def get_salary_distribution():
        """
        薪资区间分布（饼图/环形图数据）
        返回格式：[{"name": "10K以上", "value": 34}, ...]
        """
        results = db.session.query(
            EmploymentInfo.salary_range,
            func.count(EmploymentInfo.id)
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.salary_range.isnot(None)
        ).group_by(EmploymentInfo.salary_range).all()

        return [{'name': r[0], 'value': r[1]} for r in results]

    @staticmethod
    def get_college_stats():
        """
        各学院就业率统计（横向对比柱状图）
        """
        results = db.session.query(
            EmploymentInfo.college,
            func.count(EmploymentInfo.id).label('total'),
            func.sum(
                db.case(
                    (EmploymentInfo.employ_status.in_(
                        ['已就业', '升学', '自主创业']), 1),
                    else_=0
                )
            ).label('employed')
        ).filter(
            EmploymentInfo.audit_status == 'approved'
        ).group_by(EmploymentInfo.college).all()

        return [{
            'college': r[0],
            'total': r[1],
            'employed': int(r[2] or 0),
            'rate': round(int(r[2] or 0) / r[1] * 100, 2) if r[1] > 0 else 0
        } for r in results]

    @staticmethod
    def get_major_match_rate():
        """
        专业匹配度统计
        """
        total = EmploymentInfo.query.filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业'
        ).count()
        matched = EmploymentInfo.query.filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.is_major_matched == True
        ).count()

        return {
            'total': total,
            'matched': matched,
            'match_rate': round(matched / total * 100, 2) if total > 0 else 0
        }

    @staticmethod
    def get_employment_trend():
        """
        就业率月度趋势（折线图）
        按提交月份统计累计就业率
        """
        # SQLite 使用 strftime 代替 date_format
        from sqlalchemy import text
        results = db.session.query(
            func.strftime('%Y-%m', EmploymentInfo.submitted_at).label('month'),
            func.count(EmploymentInfo.id)
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.submitted_at.isnot(None)
        ).group_by('month').order_by('month').all()

        return [{'month': r[0], 'value': r[1]} for r in results]

    # ========== 以下为按角色过滤的方法 ==========
    
    @staticmethod
    def get_overview_for_user(user):
        """根据用户角色返回总览数据"""
        query = EmploymentInfo.query.filter_by(audit_status='approved')
        
        # 辅导员：只看本班级
        if user.role.name == 'counselor':
            query = query.filter_by(class_name=user.class_name)
        # 院系管理员：只看本学院
        elif user.role.name == 'department':
            query = query.filter_by(college=user.college)
        # 学生：只看本班级
        elif user.role.name == 'student':
            query = query.filter_by(class_name=user.class_name)
        # 教师（就业办）：看全校，但侧重各学院对比
        elif user.role.name == 'teacher':
            # 教师可以看到全校数据
            pass
        # 系统管理员：看全部，但主要展示系统信息
        elif user.role.name == 'admin':
            # 管理员不显示就业率，显示系统统计数据
            total_users = User.query.count()
            total_students = EmploymentInfo.query.count()
            return {
                'total_graduates': total_students,
                'employed_count': 0,
                'studying_count': 0,
                'pending_count': 0,
                'employment_rate': 0,  # 管理员不显示就业率
                'signed_count': 0,
                'unsigned_count': 0,
                'system_info': True  # 标记为系统视图
            }
        
        total = query.count()
        employed = query.filter_by(employ_status='已就业').count()
        studying = query.filter_by(employ_status='升学').count()
        
        employment_rate = round((employed + studying) / total * 100, 2) if total > 0 else 0
        
        return {
            'total_graduates': total,
            'employed_count': employed,
            'studying_count': studying,
            'pending_count': total - employed - studying,
            'employment_rate': employment_rate,
            'signed_count': employed,
            'unsigned_count': total - employed - studying,
        }
    
    @staticmethod
    def get_province_distribution_for_user(user):
        """根据用户角色返回省份分布"""
        query = db.session.query(
            EmploymentInfo.province,
            func.count(EmploymentInfo.id)
        ).filter(EmploymentInfo.audit_status == 'approved')
        
        if user.role.name == 'counselor':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name == 'department':
            query = query.filter_by(college=user.college)
        elif user.role.name == 'student':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name in ['teacher', 'admin']:
            return []  # 教师和 administrator 不显示地域分布
        
        results = query.filter(
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.province.isnot(None),
            EmploymentInfo.province != ''
        ).group_by(EmploymentInfo.province).all()
        
        return [{'name': r[0], 'value': int(r[1])} for r in results if r[0]]
    
    @staticmethod
    def get_industry_distribution_for_user(user):
        """根据用户角色返回行业分布"""
        query = db.session.query(
            EmploymentInfo.industry,
            func.count(EmploymentInfo.id)
        ).filter(EmploymentInfo.audit_status == 'approved')
        
        if user.role.name == 'counselor':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name == 'department':
            query = query.filter_by(college=user.college)
        elif user.role.name == 'student':
            query = query.filter_by(class_name=user.class_name)
        # 教师和 administrator 也能看到行业分布
        
        results = query.filter(
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.industry.isnot(None)
        ).group_by(EmploymentInfo.industry).order_by(func.count(EmploymentInfo.id).desc()).all()
        
        return [{'name': r[0], 'value': r[1]} for r in results]
    
    @staticmethod
    def get_salary_distribution_for_user(user):
        """根据用户角色返回薪资分布"""
        query = db.session.query(
            EmploymentInfo.salary_range,
            func.count(EmploymentInfo.id)
        ).filter(EmploymentInfo.audit_status == 'approved')
        
        if user.role.name == 'counselor':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name == 'department':
            query = query.filter_by(college=user.college)
        elif user.role.name == 'student':
            query = query.filter_by(class_name=user.class_name)
        # 教师和 administrator 也能看到薪资分布
        
        results = query.filter(
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.salary_range.isnot(None)
        ).group_by(EmploymentInfo.salary_range).all()
        
        return [{'name': r[0], 'value': r[1]} for r in results]
    
    @staticmethod
    def get_college_stats_for_user(user):
        """根据用户角色返回学院统计"""
        # 学生和辅导员：只显示本班级所在学院
        if user.role.name in ['student', 'counselor']:
            results = db.session.query(
                EmploymentInfo.college,
                func.count(EmploymentInfo.id).label('total'),
                func.sum(
                    db.case(
                        (EmploymentInfo.employ_status.in_(
                            ['已就业', '升学', '自主创业']), 1),
                        else_=0
                    )
                ).label('employed')
            ).filter(
                EmploymentInfo.audit_status == 'approved',
                EmploymentInfo.college == user.college
            ).group_by(EmploymentInfo.college).all()
            
            return [{
                'college': r[0],
                'total': r[1],
                'employed': int(r[2] or 0),
                'rate': round(int(r[2] or 0) / r[1] * 100, 2) if r[1] > 0 else 0
            } for r in results]
        
        # 院系管理员：显示本学院
        elif user.role.name == 'department':
            results = db.session.query(
                EmploymentInfo.college,
                func.count(EmploymentInfo.id).label('total'),
                func.sum(
                    db.case(
                        (EmploymentInfo.employ_status.in_(
                            ['已就业', '升学', '自主创业']), 1),
                        else_=0
                    )
                ).label('employed')
            ).filter(
                EmploymentInfo.audit_status == 'approved',
                EmploymentInfo.college == user.college
            ).group_by(EmploymentInfo.college).all()
            
            return [{
                'college': r[0],
                'total': r[1],
                'employed': int(r[2] or 0),
                'rate': round(int(r[2] or 0) / r[1] * 100, 2) if r[1] > 0 else 0
            } for r in results]
        
        # 教师（就业办）：显示各学院对比
        elif user.role.name == 'teacher':
            results = db.session.query(
                EmploymentInfo.college,
                func.count(EmploymentInfo.id).label('total'),
                func.sum(
                    db.case(
                        (EmploymentInfo.employ_status.in_(
                            ['已就业', '升学', '自主创业']), 1),
                        else_=0
                    )
                ).label('employed')
            ).filter(
                EmploymentInfo.audit_status == 'approved'
            ).group_by(EmploymentInfo.college).all()
            
            return [{
                'college': r[0],
                'total': r[1],
                'employed': int(r[2] or 0),
                'rate': round(int(r[2] or 0) / r[1] * 100, 2) if r[1] > 0 else 0
            } for r in results]
        
        # 系统管理员：显示系统配置信息而非学院统计
        elif user.role.name == 'admin':
            return []  # 管理员不显示学院统计
        
        # 默认：显示各学院对比
        else:
            results = db.session.query(
                EmploymentInfo.college,
                func.count(EmploymentInfo.id).label('total'),
                func.sum(
                    db.case(
                        (EmploymentInfo.employ_status.in_(
                            ['已就业', '升学', '自主创业']), 1),
                        else_=0
                    )
                ).label('employed')
            ).filter(
                EmploymentInfo.audit_status == 'approved'
            ).group_by(EmploymentInfo.college).all()
            
            return [{
                'college': r[0],
                'total': r[1],
                'employed': int(r[2] or 0),
                'rate': round(int(r[2] or 0) / r[1] * 100, 2) if r[1] > 0 else 0
            } for r in results]
    
    @staticmethod
    def get_major_match_rate_for_user(user):
        """根据用户角色返回专业匹配度"""
        query = EmploymentInfo.query.filter_by(audit_status='approved')
        
        if user.role.name == 'counselor':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name == 'department':
            query = query.filter_by(college=user.college)
        elif user.role.name == 'student':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name == 'admin':
            return {'total': 0, 'matched': 0, 'match_rate': 0}  # 管理员不显示
        
        total = query.filter_by(employ_status='已就业').count()
        matched = query.filter_by(
            employ_status='已就业',
            is_major_matched=True
        ).count()
        
        return {
            'total': total,
            'matched': matched,
            'match_rate': round(matched / total * 100, 2) if total > 0 else 0
        }
    
    @staticmethod
    def get_employment_trend_for_user(user):
        """根据用户角色返回就业趋势"""
        from sqlalchemy import text
        query = db.session.query(
            func.strftime('%Y-%m', EmploymentInfo.submitted_at).label('month'),
            func.count(EmploymentInfo.id)
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.submitted_at.isnot(None)
        )
        
        if user.role.name == 'counselor':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name == 'department':
            query = query.filter_by(college=user.college)
        elif user.role.name == 'student':
            query = query.filter_by(class_name=user.class_name)
        elif user.role.name == 'admin':
            return []  # 管理员不显示趋势
        
        results = query.group_by('month').order_by('month').all()
        
        return [{'month': r[0], 'value': r[1]} for r in results]
    
    @staticmethod
    def get_employment_type_distribution():
        """
        就业类型分布（饼图数据）
        返回格式：[{"name": "已就业", "value": 280}, ...]
        """
        results = db.session.query(
            EmploymentInfo.employ_status,
            func.count(EmploymentInfo.id)
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status.in_(['已就业', '升学', '自主创业', '参军入伍', '待就业', '暂不就业'])
        ).group_by(EmploymentInfo.employ_status).all()
        
        # 颜色映射
        color_map = {
            '已就业': '#00bcd4',
            '升学': '#4caf50',
            '自主创业': '#ff9800',
            '参军入伍': '#f44336',
            '待就业': '#ffeb3b',
            '暂不就业': '#9e9e9e'
        }
        
        return [{
            'name': r[0] or '其他',
            'value': r[1],
            'color': color_map.get(r[0], '#00bcd4')
        } for r in results if r[0]]
    
    @staticmethod
    def get_exam_prep_distribution():
        """
        考公考研分布（柱状图数据）
        基于就业状态和行业分布估算
        返回格式：[{"name": "文学院", "value": 30, "gov_prep": 20, "post_prep": 10}, ...]
        """
        # 升学 = 考研
        postgraduate_results = db.session.query(
            EmploymentInfo.college,
            func.count(EmploymentInfo.id).label('count')
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '升学'
        ).group_by(EmploymentInfo.college).all()
        
        postgraduate_map = {r[0]: int(r[1]) for r in postgraduate_results}
        
        # 考公：在政府机关就业的学生
        government_results = db.session.query(
            EmploymentInfo.college,
            func.count(EmploymentInfo.id).label('count')
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.company_type == '机关事业'
        ).group_by(EmploymentInfo.college).all()
        
        government_map = {r[0]: int(r[1]) for r in government_results}
        
        # 获取所有学院
        all_colleges = db.session.query(EmploymentInfo.college).filter(
            EmploymentInfo.audit_status == 'approved'
        ).distinct().all()
        
        return [{
            'name': college[0],
            'value': (postgraduate_map.get(college[0], 0) + 
                     government_map.get(college[0], 0)),
            'gov_prep': government_map.get(college[0], 0),
            'post_prep': postgraduate_map.get(college[0], 0)
        } for college in all_colleges if college[0]]
    
    @staticmethod
    def get_college_salary_stats():
        """
        各学院平均薪资统计（柱状图数据）
        返回格式：[{"name": "文学院", "value": 6500}, ...]
        """
        # 由于薪资是区间，这里取区间中值估算
        salary_map = {
            '4K 以下': 3000,
            '4K-6K': 5000,
            '6K-10K': 8000,
            '10K 以上': 12000
        }
        
        results = db.session.query(
            EmploymentInfo.college,
            EmploymentInfo.salary_range,
            func.count(EmploymentInfo.id).label('count')
        ).filter(
            EmploymentInfo.audit_status == 'approved',
            EmploymentInfo.employ_status == '已就业',
            EmploymentInfo.salary_range.isnot(None)
        ).group_by(EmploymentInfo.college, EmploymentInfo.salary_range).all()
        
        # 按学院汇总
        college_salary = {}
        for r in results:
            college = r[0]
            salary_range = r[1]
            count = int(r[2])
            mid_salary = salary_map.get(salary_range, 5000)
            
            if college not in college_salary:
                college_salary[college] = {'total': 0, 'count': 0}
            
            college_salary[college]['total'] += mid_salary * count
            college_salary[college]['count'] += count
        
        # 计算平均值
        return [{
            'name': college,
            'value': round(data['total'] / data['count']) if data['count'] > 0 else 0
        } for college, data in college_salary.items() if college]
