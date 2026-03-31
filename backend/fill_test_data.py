"""
===================================================
完整测试数据填充脚本
---------------------------------------------------
作用：为数据大屏和各个模块填充丰富的测试数据
包括：各学院学生、就业信息、审核数据等
调用：python fill_test_data.py
===================================================
"""
from app import create_app
from app.extensions import db
from app.models.user import User, Role
from app.models.student import EmploymentInfo
from app.models.dictionary import Dictionary
from datetime import datetime
import random

app = create_app()

# 学院列表
COLLEGES = [
    '数学与计算机科学学院',
    '教育学院',
    '人文学院',
    '化学与生命科学学院',
    '经济与管理学院',
    '美术与艺术设计学院',
    '体育学院',
    '音乐学院',
    '外国语学院',
    '地理科学与旅游管理学院',
    '物理与电子科学学院',
    '政治与公共管理学院'
]

# 专业映射
MAJORS_MAP = {
    '数学与计算机科学学院': ['计算机科学与技术', '软件工程', '数据科学与大数据技术', '物联网工程'],
    '教育学院': ['教育学', '学前教育', '小学教育', '教育技术学'],
    '人文学院': ['汉语言文学', '历史学', '新闻学', '广告学'],
    '化学与生命科学学院': ['化学', '应用化学', '生物技术', '生物科学'],
    '经济与管理学院': ['经济学', '工商管理', '会计学', '市场营销'],
    '美术与艺术设计学院': ['美术学', '视觉传达设计', '环境设计', '产品设计'],
    '体育学院': ['体育教育', '运动训练', '社会体育指导与管理'],
    '音乐学院': ['音乐学', '音乐表演', '舞蹈学'],
    '外国语学院': ['英语', '日语', '商务英语'],
    '地理科学与旅游管理学院': ['地理科学', '旅游管理', '酒店管理'],
    '物理与电子科学学院': ['物理学', '电子信息科学与技术', '通信工程'],
    '政治与公共管理学院': ['政治学与行政学', '公共事业管理', '行政管理']
}

# 就业状态分布
EMPLOY_STATUS_LIST = [
    ('已就业', 60),
    ('待就业', 5),
    ('升学', 20),
    ('自主创业', 3),
    ('参军入伍', 2),
    ('暂不就业', 10)
]

# 单位性质
COMPANY_TYPES = ['国企', '民企', '外企', '机关事业单位', '其他']

# 行业
INDUSTRIES = [
    'IT 互联网', '教育', '金融', '制造业', '政府机关',
    '医疗健康', '建筑工程', '传媒文化', '商贸零售', '农林牧渔'
]

# 薪资区间
SALARY_RANGES = ['4K 以下', '4K-6K', '6K-10K', '10K 以上']

# 省份和城市
PROVINCE_CITY_MAP = {
    '云南省': ['昆明市', '曲靖市', '玉溪市', '大理市'],
    '北京市': ['北京市'],
    '上海市': ['上海市'],
    '广东省': ['广州市', '深圳市', '东莞市'],
    '浙江省': ['杭州市', '宁波市', '温州市'],
    '江苏省': ['南京市', '苏州市', '无锡市'],
    '四川省': ['成都市', '绵阳市'],
    '湖北省': ['武汉市', '宜昌市'],
}


def fill_students_and_employment():
    """填充学生用户和就业信息"""
    with app.app_context():
        # 获取角色
        student_role = Role.query.filter_by(name='student').first()
        
        # 删除所有就业信息
        EmploymentInfo.query.delete()
        
        # 删除所有已有学生用户
        User.query.filter_by(role_id=student_role.id).delete()
        
        db.session.commit()
        
        print(f'已清理旧学生数据，开始创建新数据...')
        
        # 为每个学院创建学生
        student_id_counter = 20220001
        
        for college in COLLEGES:
            majors = MAJORS_MAP[college]
            students_per_major = 15  # 每个专业 15 个学生
            
            for major in majors:
                for class_num in range(1, 3):  # 2 个班
                    for i in range(students_per_major):
                        student_id_counter += 1
                        
                        # 检查是否已存在
                        username = f'stu_{student_id_counter}'
                        if User.query.filter_by(username=username).first():
                            continue
                        
                        # 创建学生用户
                        student = User(
                            username=username,
                            real_name=f'{college}{major}{class_num}班学生{i+1}',
                            college=college,
                            major=major,
                            class_name=f'{major}{class_num}班',
                            role_id=student_role.id
                        )
                        student.set_password('123456')
                        db.session.add(student)
                        db.session.flush()  # 获取 user_id
                        
                        # 随机就业状态
                        status = random.choices(
                            [s[0] for s in EMPLOY_STATUS_LIST],
                            weights=[s[1] for s in EMPLOY_STATUS_LIST]
                        )[0]
                        
                        # 创建就业信息
                        employment = create_employment_info(
                            student_id=username,  # 使用 username 作为学号
                            name=student.real_name,
                            gender=random.choice(['男', '女']),
                            college=college,
                            major=major,
                            class_name=f'{major}{class_num}班',
                            graduation_year=2026,
                            status=status
                        )
                        employment.user_id = student.id
                        db.session.add(employment)
                        
                        if student_id_counter % 50 == 0:
                            print(f'已创建 {student_id_counter} 个学生数据...')
        
        db.session.commit()
        print(f'\n✓ 学生数据创建完成！')


def create_employment_info(student_id, name, gender, college, major, class_name, 
                          graduation_year, status):
    """创建就业信息记录"""
    employment = EmploymentInfo(
        student_id=student_id,
        name=name,
        gender=gender,
        college=college,
        major=major,
        class_name=class_name,
        graduation_year=graduation_year,
        employ_status=status,
        audit_status='approved'  # 已通过审核
    )
    
    # 根据就业状态填充不同字段
    if status == '已就业':
        province = random.choice(list(PROVINCE_CITY_MAP.keys()))
        city = random.choice(PROVINCE_CITY_MAP[province])
        
        employment.company_name = f'{province}{random.choice(["科技", "教育", "金融", "制造", "贸易"])}有限公司'
        employment.company_type = random.choice(COMPANY_TYPES)
        employment.industry = random.choice(INDUSTRIES)
        employment.job_title = f'{random.choice(["软件", "产品", "市场", "销售", "运营"])}{random.choice(["工程师", "专员", "助理", "经理"])}'
        employment.province = province
        employment.city = city
        employment.salary_range = random.choice(SALARY_RANGES)
        employment.is_major_matched = random.choice([True, True, True, False])  # 75% 对口
        employment.submitted_at = datetime.now()
        
    elif status == '升学':
        universities = ['北京大学', '清华大学', '复旦大学', '上海交通大学', '浙江大学', 
                       '南京大学', '武汉大学', '中山大学', '四川大学', '云南大学']
        employment.further_education = random.choice(universities)
        employment.submitted_at = datetime.now()
        
    elif status == '自主创业':
        employment.company_name = f'{random.choice(["创新", "科技", "创业"])}工作室'
        employment.industry = random.choice(INDUSTRIES)
        employment.province = random.choice(list(PROVINCE_CITY_MAP.keys()))
        employment.city = random.choice(PROVINCE_CITY_MAP[employment.province])
        employment.salary_range = random.choice(['4K-6K', '6K-10K', '10K 以上'])
        employment.submitted_at = datetime.now()
        
    elif status == '参军入伍':
        employment.other_description = '参军入伍'
        employment.submitted_at = datetime.now()
    
    return employment


def fill_counselors():
    """为每个学院创建辅导员"""
    with app.app_context():
        counselor_role = Role.query.filter_by(name='counselor').first()
        
        for college in COLLEGES:
            username = f'counselor_{college[:2]}'
            if not User.query.filter_by(username=username).first():
                counselor = User(
                    username=username,
                    real_name=f'{college}辅导员',
                    college=college,
                    role_id=counselor_role.id
                )
                counselor.set_password('123456')
                db.session.add(counselor)
        
        db.session.commit()
        print('✓ 辅导员数据创建完成！')


def fill_department_admins():
    """为每个学院创建院系管理员"""
    with app.app_context():
        dept_role = Role.query.filter_by(name='department').first()
        
        for college in COLLEGES:
            username = f'dept_{college[:2]}'
            if not User.query.filter_by(username=username).first():
                dept = User(
                    username=username,
                    real_name=f'{college}管理员',
                    college=college,
                    role_id=dept_role.id
                )
                dept.set_password('123456')
                db.session.add(dept)
        
        db.session.commit()
        print('✓ 院系管理员数据创建完成！')


def fill_teachers():
    """创建更多就业办老师"""
    with app.app_context():
        teacher_role = Role.query.filter_by(name='teacher').first()
        
        teachers = [
            ('teacher002', '钱老师（就业办）', '就业指导中心'),
            ('teacher003', '孙老师（就业办）', '就业指导中心'),
            ('teacher004', '李老师（就业办）', '就业指导中心'),
        ]
        
        for username, real_name, college in teachers:
            if not User.query.filter_by(username=username).first():
                teacher = User(
                    username=username,
                    real_name=real_name,
                    college=college,
                    role_id=teacher_role.id
                )
                teacher.set_password('123456')
                db.session.add(teacher)
        
        db.session.commit()
        print('✓ 就业办老师数据创建完成！')


if __name__ == '__main__':
    print('=' * 60)
    print('开始填充测试数据...')
    print('=' * 60)
    
    print('\n1. 创建学生用户和就业信息...')
    fill_students_and_employment()
    
    print('\n2. 创建辅导员...')
    fill_counselors()
    
    print('\n3. 创建院系管理员...')
    fill_department_admins()
    
    print('\n4. 创建就业办老师...')
    fill_teachers()
    
    print('\n' + '=' * 60)
    print('✓ 所有测试数据填充完成！')
    print('=' * 60)
    print('\n创建的账号示例：')
    print('  学生：stu_20220001 ~ stu_20220XXX，密码：123456')
    print('  辅导员：counselor_数学，密码：123456')
    print('  院系管理员：dept_数学，密码：123456')
    print('  就业办老师：teacher002~004，密码：123456')
    print('\n数据大屏将显示丰富的统计数据！')
