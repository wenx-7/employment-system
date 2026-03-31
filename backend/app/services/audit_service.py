"""
===================================================
审核流程业务服务
---------------------------------------------------
作用：辅导员初审、院系管理员终审的核心逻辑
实现：三级审核状态机，每次操作记录日志
调用：被 views/counselor.py和views/department.py调用
===================================================
状态流转图：
  draft -> submitted -> counselor_approved -> approved (counselor_rejected     dept_rejected)
===================================================
"""
from app.extensions import db
from app.models.student import EmploymentInfo
from app.models.audit_log import AuditLog


class AuditService:

    @staticmethod
    def counselor_review(operator, employment_id, action, comment=''):
        """
        辅导员初审
        参数：
          - operator: 当前操作的辅导员用户对象
          - employment_id: 就业信息 ID
          - action: 'approve' 或 'reject'
          - comment: 审核意见
        
        权限校验规则：
          1. 辅导员只能审核自己学院的学生（通过 college 字段匹配）
          2. 如果辅导员有 organization_code，则优先按组织代码匹配
        """
        info = EmploymentInfo.query.get(employment_id)
        if not info:
            return None, '就业信息不存在'
        if info.audit_status != 'submitted':
            return None, '当前状态不允许初审操作'

        # 权限校验：优先使用 organization_code，其次使用 college 字段
        if operator.organization_code:
            # 有组织机构代码，必须匹配学生的学院代码
            if info.college != operator.organization_code:
                return None, '只能审核本学院学生（组织代码不匹配）'
        elif operator.college:
            # 无组织代码，使用传统的 college 字段匹配
            if info.college != operator.college:
                return None, '只能审核本学院学生（学院不匹配）'
        else:
            return None, '辅导员未设置所属学院，无法审核'

        old_status = info.audit_status
        if action == 'approve':
            info.audit_status = 'counselor_approved'
        elif action == 'reject':
            info.audit_status = 'counselor_rejected'
        else:
            return None, '无效的审核操作'

        info.audit_comment = comment

        # 记录审核日志
        log = AuditLog(
            employment_id=info.id,
            operator_id=operator.id,
            action=action,
            from_status=old_status,
            to_status=info.audit_status,
            comment=comment
        )
        db.session.add(log)
        db.session.commit()

        return info.to_dict(), None

    @staticmethod
    def department_review(operator, employment_id, action, comment=''):
        """
        院系管理员终审
        只有辅导员已通过 (counselor_approved) 的记录才可终审
        
        权限校验规则：
          1. 院系管理员只能审核自己学院的学生
          2. 如果管理员有 organization_code，则优先按组织代码匹配
        """
        info = EmploymentInfo.query.get(employment_id)
        if not info:
            return None, '就业信息不存在'
        if info.audit_status != 'counselor_approved':
            return None, '当前状态不允许终审操作'

        # 权限校验：优先使用 organization_code，其次使用 college 字段
        if operator.organization_code:
            # 有组织机构代码，必须匹配学生的学院代码
            if info.college != operator.organization_code:
                return None, '只能审核本学院学生（组织代码不匹配）'
        elif operator.college:
            # 无组织代码，使用传统的 college 字段匹配
            if info.college != operator.college:
                return None, '只能审核本学院学生（学院不匹配）'
        else:
            return None, '院系管理员未设置所属学院，无法审核'

        old_status = info.audit_status
        if action == 'approve':
            info.audit_status = 'approved'
        elif action == 'reject':
            info.audit_status = 'dept_rejected'
        else:
            return None, '无效的审核操作'

        info.audit_comment = comment

        log = AuditLog(
            employment_id=info.id,
            operator_id=operator.id,
            action=action,
            from_status=old_status,
            to_status=info.audit_status,
            comment=comment
        )
        db.session.add(log)
        db.session.commit()

        return info.to_dict(), None

    @staticmethod
    def get_pending_list(user=None, college=None, status='submitted', page=1,
                         per_page=20):
        """
        获取待审核列表
        支持按学院、状态筛选，分页返回
        
        参数：
          - user: 当前用户对象（用于权限过滤）
          - college: 学院名称（兼容旧接口）
          - status: 审核状态
          - page: 页码
          - per_page: 每页数量
        
        列表隔离规则：
          1. 如果提供了 user 对象，根据用户的 organization_code 或 college 自动过滤
          2. 如果没有 user，则使用传入的 college 参数（兼容旧代码）
          3. admin 角色不受限制（需要上层调用时判断）
        """
        query = EmploymentInfo.query.filter_by(audit_status=status)
        
        # 优先使用用户的组织归属进行过滤
        if user:
            if user.organization_code:
                # 有组织机构代码，按组织代码过滤
                query = query.filter_by(college=user.organization_code)
            elif user.college:
                # 无组织代码，按 college 字段过滤
                query = query.filter_by(college=user.college)
            # 如果都没有，不过滤（这种情况应该被权限检查拦截）
        elif college:
            # 兼容旧接口：使用传入的 college 参数
            query = query.filter_by(college=college)

        pagination = query.order_by(
            EmploymentInfo.submitted_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': [item.to_dict() for item in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }

    @staticmethod
    def get_employment_detail(employment_id, operator=None):
        """
        获取就业信息详情
        参数：
          - employment_id: 就业信息 ID
          - operator: 当前操作用户对象（用于权限校验）
        
        权限校验规则：
          1. 辅导员和院系管理员只能查看本学院学生的信息
          2. admin 角色可以查看所有信息
        """
        info = EmploymentInfo.query.get(employment_id)
        if not info:
            return None, '就业信息不存在'
        
        # 权限校验（如果提供了用户对象）
        if operator and operator.role and operator.role.name in ['counselor', 'department']:
            if operator.organization_code:
                if info.college != operator.organization_code:
                    return None, '无权查看其他学院学生的信息（组织代码不匹配）'
            elif operator.college:
                if info.college != operator.college:
                    return None, '无权查看其他学院学生的信息（学院不匹配）'
            else:
                return None, '用户未设置所属组织，无法查看'
        
        return info.to_dict(), None
