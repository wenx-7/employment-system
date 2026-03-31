"""
添加测试数据脚本
"""
import sys
import os
import random

# 添加后端路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import create_app
from app.extensions import db
from app.models.student import EmploymentInfo
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    # 先清理旧数据
    EmploymentInfo.query.delete()
    db.session.commit()
    print('🗑️  已清理旧数据')
    
    # 添加 1000 条测试数据，模拟真实场景
    test_data = []
    
    # 省份分布（增加差异度，让地图有明显的高低值）
    provinces = [
        ('北京', 80), ('上海', 70), ('广东', 120), ('浙江', 90), ('江苏', 85),
        ('四川', 60), ('湖北', 55), ('陕西', 45), ('山东', 65), ('河南', 50),
        ('湖南', 40), ('福建', 35), ('安徽', 30), ('辽宁', 25), ('重庆', 40),
        ('云南', 20), ('贵州', 15), ('甘肃', 10), ('新疆', 8), ('黑龙江', 12)
    ]
    
    # 行业分布（拉开差距，IT 行业最多）
    industries = [
        ('it', 350),           # 35% - 最多
        ('education_ind', 150), # 15%
        ('finance', 120),       # 12%
        ('manufacture', 100),   # 10%
        ('government', 80),     # 8%
        ('medical', 60),        # 6%
        ('media', 50),          # 5%
        ('trade', 40),          # 4%
        ('agriculture', 30),    # 3%
        ('construction', 20)    # 2%
    ]
    
    # 薪资分布（符合实际，中等薪资为主）
    salaries = [
        ('below_4k', 80),    # 8%
        ('4k_6k', 350),      # 35%
        ('6k_10k', 420),     # 42%
        ('above_10k', 150)   # 15%
    ]
    
    # 就业状态（更真实的分布）
    statuses = [
        ('已就业', 650),      # 65%
        ('待就业', 120),      # 12% - 有未就业的
        ('升学', 150),        # 15%
        ('自主创业', 40),     # 4%
        ('参军入伍', 20),     # 2%
        ('暂不就业', 20)      # 2%
    ]
    
    colleges = [
        ('数学与计算机科学学院', 250),
        ('教育学院', 150),
        ('经济与管理学院', 180),
        ('人文学院', 100),
        ('外国语学院', 80),
        ('化学与生命科学学院', 90),
        ('美术与艺术设计学院', 60),
        ('体育学院', 40),
        ('音乐学院', 30),
        ('地理科学与旅游管理学院', 70),
        ('物理与电子科学学院', 100),
        ('政治与公共管理学院', 50)
    ]
    
    # 展开省份数据
    province_list = []
    for prov, count in provinces:
        province_list.extend([prov] * count)
    
    # 展开行业数据
    industry_list = []
    for ind, count in industries:
        industry_list.extend([ind] * count)
    
    # 展开薪资数据
    salary_list = []
    for sal, count in salaries:
        salary_list.extend([sal] * count)
    
    # 展开学院数据
    college_list = []
    for col, count in colleges:
        college_list.extend([col] * count)
    
    # 生成 1000 条数据
    idx = 0
    for status, target_count in statuses:
        for _ in range(target_count):
            if idx >= 1000:
                break
            
            # 随机生成过去 6 个月的日期
            days_ago = random.randint(0, 180)
            submit_date = datetime.now() - timedelta(days=days_ago)
            
            # 根据就业状态生成相关数据
            if status == '已就业':
                company = f'{random.choice(["科技", "网络", "信息", "软件", "智能", "数据", "创新", "数字"]) }{random.choice(["有限", "股份", "集团", "控股"]) }公司{idx+1}'
                industry = random.choice(industry_list)
                salary = random.choice(salary_list)
                job_title = random.choice(['软件工程师', '产品助理', '数据分析师', '运营专员', '教师', '金融专员', '设计师', '市场专员', '会计', '行政', '销售', '技术支持'])
                province = random.choice(province_list)
                further_edu = None
            elif status == '升学':
                company = None
                industry = None
                salary = None
                job_title = None
                province = None
                further_edu = random.choice(['北京大学', '清华大学', '复旦大学', '上海交通大学', '浙江大学', '南京大学', '武汉大学', '中山大学', '四川大学', '厦门大学'])
            elif status == '自主创业':
                company = f'{random.choice(["创新", "创业", "创客", "青年"]) }{random.choice(["工作室", "创业园", "孵化器"]) }{idx+1}'
                industry = random.choice(['it', 'media', 'trade'])
                salary = random.choice(['4k_6k', '6k_10k'])
                job_title = '创始人'
                province = random.choice(['北京', '上海', '广东', '浙江'])
                further_edu = None
            elif status == '参军入伍':
                company = '中国人民解放军'
                industry = 'government'
                salary = '4k_6k'
                job_title = '军人'
                province = random.choice(['北京', '四川', '陕西', '江苏'])
                further_edu = None
            else:  # 待就业、暂不就业
                company = None
                industry = None
                salary = None
                job_title = None
                province = None
                further_edu = None
            
            college = random.choice(college_list)
            
            info = EmploymentInfo(
                user_id=idx+11,
                student_id=f'2020{idx+1:04d}',
                name=f'{random.choice(["张", "李", "王", "刘", "陈", "杨", "黄", "赵", "周", "吴", "徐", "孙", "马", "朱", "胡"])}{random.choice(["伟", "芳", "娜", "敏", "静", "丽", "强", "磊", "军", "洋", "勇", "杰", "涛", "明", "辉"])}',
                gender=random.choice(['男', '女']),
                college=college,
                major=random.choice(['计算机科学与技术', '软件工程', '网络工程', '教育技术学', '工商管理', '会计学', '汉语言文学', '英语', '数学与应用数学', '物理学', '化学', '生物科学', '音乐学', '美术学', '体育教育', '旅游管理', '电子信息工程']),
                class_name=f'2020 级{random.randint(1, 5)}班',
                graduation_year=2024,
                employ_status=status,
                company_name=company,
                industry=industry,
                province=province,
                salary_range=salary,
                job_title=job_title,
                audit_status='approved' if status in ['已就业', '升学', '自主创业', '参军入伍'] else 'draft',
                submitted_at=submit_date if status in ['已就业', '升学', '自主创业', '参军入伍'] else None
            )
            
            if status == '升学':
                info.further_education = further_edu
            
            test_data.append(info)
            idx += 1
    
    # 批量添加
    for item in test_data:
        db.session.add(item)
    
    db.session.commit()
    print(f'✅ 成功添加 {len(test_data)} 条测试数据')
    
    # 统计各状态数量
    print('\n📊 就业状态分布:')
    for status, _ in statuses:
        count = EmploymentInfo.query.filter_by(employ_status=status).count()
        percentage = count / 1000 * 100
        print(f'  - {status}: {count}人 ({percentage:.1f}%)')
    
    # 统计省份分布前 10
    print('\n🗺️  省份分布 TOP10:')
    from sqlalchemy import func
    results = db.session.query(
        EmploymentInfo.province,
        func.count(EmploymentInfo.id)
    ).filter(
        EmploymentInfo.province.isnot(None)
    ).group_by('province').order_by(func.count(EmploymentInfo.id).desc()).limit(10).all()
    
    for prov, count in results:
        print(f'  - {prov}: {count}人')
    
    # 统计行业分布
    print('\n💼 行业分布:')
    results = db.session.query(
        EmploymentInfo.industry,
        func.count(EmploymentInfo.id)
    ).filter(
        EmploymentInfo.industry.isnot(None)
    ).group_by('industry').order_by(func.count(EmploymentInfo.id).desc()).all()
    
    for ind, count in results:
        print(f'  - {ind}: {count}人')
