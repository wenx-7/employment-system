from app import create_app
from app.models.student import EmploymentInfo

app = create_app()

with app.app_context():
    infos = EmploymentInfo.query.all()
    print(f'总数据：{len(infos)}')
    
    approved = EmploymentInfo.query.filter_by(audit_status='approved').count()
    print(f'终审通过（approved）: {approved}')
    
    submitted = EmploymentInfo.query.filter_by(audit_status='submitted').count()
    print(f'待审核（submitted）: {submitted}')
    
    counselor_approved = EmploymentInfo.query.filter_by(audit_status='counselor_approved').count()
    print(f'辅导员已通过（counselor_approved）: {counselor_approved}')
    
    print('\n数据状态分布:')
    for status in ['draft', 'submitted', 'counselor_approved', 'counselor_rejected', 'approved', 'dept_rejected']:
        count = EmploymentInfo.query.filter_by(audit_status=status).count()
        print(f'  {status}: {count}')
