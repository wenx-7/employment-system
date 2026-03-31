"""
检查数据库数据
"""
from app import create_app
from app.extensions import db
from app.models.student import EmploymentInfo
from app.models.user import User

app = create_app()

with app.app_context():
    # 检查学生数量
    students = User.query.filter_by(role_id=1).count()
    print(f'学生用户数：{students}')
    
    # 检查就业信息数量
    employment = EmploymentInfo.query.count()
    print(f'就业信息数：{employment}')
    
    # 检查已审核的就业信息
    approved = EmploymentInfo.query.filter_by(audit_status='approved').count()
    print(f'已审核的就业信息：{approved}')
    
    # 检查就业状态分布
    print('\n就业状态分布:')
    results = db.session.query(
        EmploymentInfo.employ_status,
        db.func.count(EmploymentInfo.id)
    ).group_by(EmploymentInfo.employ_status).all()
    
    for r in results:
        print(f'  {r[0]}: {r[1]}人')
    
    # 检查关联关系
    print('\n检查关联:')
    sample = EmploymentInfo.query.first()
    if sample:
        print(f'样本数据：{sample.name} - {sample.college} - {sample.employ_status}')
        print(f'user_id: {sample.user_id}')
        user = User.query.get(sample.user_id)
        if user:
            print(f'关联用户：{user.username} - {user.real_name}')
