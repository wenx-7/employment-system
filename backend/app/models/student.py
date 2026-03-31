"""
===================================================
毕业生就业信息模型
---------------------------------------------------
作用：记录每位毕业生的就业详细信息和审核状态
实现：包含就业状态、单位信息、薪资、地域、行业等多维数据
调用：被 student/counselor/department视图及chart_service引用
===================================================
审核状态流转（三级审核流程）：
  draft -> submitted -> counselor_approved -> approved (counselor_rejected（退回修改）)
                                 dept_rejected
===================================================
"""
from app.extensions import db
from datetime import datetime


class EmploymentInfo(db.Model):
    """
    就业信息主表
    -------
    一个学生对应一条就业信息记录
    包含：基本信息 + 就业详情 + 审核状态
    """
    __tablename__ = 'employment_info'

    id = db.Column(db.Integer, primary_key=True)

    # ===== 关联学生用户 =====
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'),
                        unique=True, nullable=False,
                        comment='关联用户 ID')

    # ===== 毕业生基本信息 =====
    student_id = db.Column(db.String(20), nullable=False,
                           comment='学号')
    name = db.Column(db.String(50), nullable=False, comment='姓名')
    gender = db.Column(db.String(10), comment='性别')
    college = db.Column(db.String(100), comment='学院')
    major = db.Column(db.String(100), comment='专业')
    class_name = db.Column(db.String(50), comment='班级')
    graduation_year = db.Column(db.Integer, comment='毕业年份')

    # ===== 就业详细信息 =====
    employ_status = db.Column(
        db.String(20), default='未就业',
        comment='就业状态：已就业/待就业/升学/自主创业/参军入伍/暂不就业'
    )
    company_name = db.Column(db.String(200), comment='就业单位名称')
    company_type = db.Column(db.String(50),comment='单位性质：国企/民企/外企/机关事业/其他')
    industry = db.Column(db.String(100),
                         comment='所属行业：IT 互联网/教育/金融/制造业等')
    job_title = db.Column(db.String(100), comment='职位名称')
    province = db.Column(db.String(50), comment='就业省份')
    city = db.Column(db.String(50), comment='就业城市')
    salary_range = db.Column(
        db.String(30),
        comment='薪资区间：4K 以下/4K-6K/6K-10K/10K以上'
    )
    is_major_matched = db.Column(db.Boolean, default=True,
                                 comment='是否专业对口')

    # ===== 升学/其他去向信息 =====
    further_education = db.Column(db.String(200),comment='升学院校（升学时填写）')
    other_description = db.Column(db.Text,
                                  comment='其他去向说明')

    # ===== 三级审核状态 =====
    audit_status = db.Column(
        db.String(30), default='draft',
        comment='审核状态：draft/submitted/counselor_approved/'
                'counselor_rejected/approved/dept_rejected'
    )
    audit_comment = db.Column(db.Text, comment='最近一次审核意见')

    # ===== 时间戳 =====
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow)
    submitted_at = db.Column(db.DateTime, comment='提交审核时间')

    # 反向关联用户
    user = db.relationship('User', backref=db.backref(
        'employment', uselist=False))

    def to_dict(self):
        """转换为 API 响应字典"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'name': self.name,
            'gender': self.gender,
            'college': self.college,
            'major': self.major,
            'class_name': self.class_name,
            'graduation_year': self.graduation_year,
            'employ_status': self.employ_status,
            'company_name': self.company_name,
            'company_type': self.company_type,
            'industry': self.industry,
            'job_title': self.job_title,
            'province': self.province,
            'city': self.city,
            'salary_range': self.salary_range,
            'is_major_matched': self.is_major_matched,
            'further_education': self.further_education,
            'audit_status': self.audit_status,
            'audit_comment': self.audit_comment,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'submitted_at': self.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if self.submitted_at else None,
        }
