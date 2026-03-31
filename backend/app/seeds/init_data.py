"""
===================================================
种子数据初始化
---------------------------------------------------
作用：系统首次启动时创建默认角色、管理员、数据字典
实现：检查数据是否已存在，不重复创建
调用：被 app/__init__.py 在 create_app 时调用
===================================================
"""
from app.extensions import db
from app.models.user import Role, User
from app.models.dictionary import Dictionary


def seed_all():
    """执行所有种子数据初始化"""
    _seed_roles()
    _seed_admin()
    _seed_default_users()
    _seed_dictionaries()


def _seed_roles():
    """初始化五种系统角色"""
    roles = [
        ('student', '学生（毕业生）', '录入就业信息，提交审核'),
        ('counselor', '辅导员', '初审学生就业信息，查看本班级统计'),
        ('teacher', '教师（就业办）', '查看各学院就业率对比，全校统计数据'),
        ('department', '院系管理员', '终审就业信息，查看本学院统计'),
        ('admin', '超级管理员', '全局管理，系统运维配置'),
    ]
    for name, display, desc in roles:
        if not Role.query.filter_by(name=name).first():
            db.session.add(Role(
                name=name, display_name=display, description=desc))
    db.session.commit()


def _seed_admin():
    """创建默认超级管理员账号"""
    if not User.query.filter_by(username='admin').first():
        admin_role = Role.query.filter_by(name='admin').first()
        admin = User(
            username='admin',
            real_name='系统管理员',
            college='信息中心',
            role_id=admin_role.id
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()


def _seed_default_users():
    """创建默认用户账号（学生、辅导员、院系管理员、教师）"""
    # 创建学生账号
    if not User.query.filter_by(username='student').first():
        student_role = Role.query.filter_by(name='student').first()
        student = User(
            username='student',
            real_name='张学生',
            class_name='2020 级计算机 1 班',
            college='数学与计算机科学学院',
            major='计算机科学与技术',
            role_id=student_role.id
        )
        student.set_password('123456')
        db.session.add(student)
    
    # 创建辅导员账号
    if not User.query.filter_by(username='counselor').first():
        counselor_role = Role.query.filter_by(name='counselor').first()
        counselor = User(
            username='counselor',
            real_name='李老师',
            class_name='2020 级计算机 1 班',
            college='数学与计算机科学学院',
            role_id=counselor_role.id
        )
        counselor.set_password('123456')
        db.session.add(counselor)
    
    # 创建教师账号（就业办老师，可以查看各学院对比）
    if not User.query.filter_by(username='teacher001').first():
        teacher_role = Role.query.filter_by(name='teacher').first()
        teacher = User(
            username='teacher001',
            real_name='赵老师（就业办）',
            college='就业指导中心',
            role_id=teacher_role.id
        )
        teacher.set_password('123456')
        db.session.add(teacher)
    
    # 创建院系管理员账号
    if not User.query.filter_by(username='department').first():
        dept_role = Role.query.filter_by(name='department').first()
        dept = User(
            username='department',
            real_name='王老师',
            college='数学与计算机科学学院',
            role_id=dept_role.id
        )
        dept.set_password('123456')
        db.session.add(dept)
    
    db.session.commit()


def _seed_dictionaries():
    """初始化数据字典（学院、行业、省份等下拉选项）"""
    if Dictionary.query.first():
        return  # 已有数据则跳过

    dicts = [
        # 学院
        ('college', 'math_cs', '数学与计算机科学学院'),
        ('college', 'education', '教育学院'),
        ('college', 'literature', '人文学院'),
        ('college', 'chemistry', '化学与生命科学学院'),
        ('college', 'economics', '经济与管理学院'),
        ('college', 'art', '美术与艺术设计学院'),
        ('college', 'sports', '体育学院'),
        ('college', 'music', '音乐学院'),
        ('college', 'foreign', '外国语学院'),
        ('college', 'geography', '地理科学与旅游管理学院'),
        ('college', 'physics', '物理与电子科学学院'),
        ('college', 'politics', '政治与公共管理学院'),

        # 行业
        ('industry', 'it', 'IT 互联网'),
        ('industry', 'education_ind', '教育培训'),
        ('industry', 'finance', '金融'),
        ('industry', 'manufacture', '制造业'),
        ('industry', 'government', '政府机关'),
        ('industry', 'medical', '医疗健康'),
        ('industry', 'construction', '建筑工程'),
        ('industry', 'media', '传媒文化'),
        ('industry', 'trade', '商贸零售'),
        ('industry', 'agriculture', '农林牧渔'),

        # 薪资区间
        ('salary', 'below_4k', '4K 以下'),
        ('salary', '4k_6k', '4K-6K'),
        ('salary', '6k_10k', '6K-10K'),
        ('salary', 'above_10k', '10K以上'),

        # 就业状态
        ('employ_status', 'employed', '已就业'),
        ('employ_status', 'pending', '待就业'),
        ('employ_status', 'studying', '升学'),
        ('employ_status', 'startup', '自主创业'),
        ('employ_status', 'military', '参军入伍'),
        ('employ_status', 'not_now', '暂不就业'),
    ]

    for dtype, key, value in dicts:
        db.session.add(Dictionary(
            dict_type=dtype, dict_key=key, dict_value=value))
    db.session.commit()
