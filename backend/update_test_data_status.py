"""
更新测试数据状态为终审通过，以便数据大屏显示
"""
from app import create_app
from app.models.student import EmploymentInfo
from app.extensions import db

app = create_app()

with app.app_context():
    # 将所有 submitted 状态的数据更新为 approved
    count = EmploymentInfo.query.filter_by(audit_status='submitted').update(
        {'audit_status': 'approved'},
        synchronize_session=False
    )
    
    db.session.commit()
    
    print(f'✓ 已将 {count} 条数据更新为终审通过（approved）状态')
    
    # 验证结果
    approved = EmploymentInfo.query.filter_by(audit_status='approved').count()
    print(f'当前终审通过数据总数：{approved}')
