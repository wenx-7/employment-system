"""
===================================================
数据导出业务服务
---------------------------------------------------
作用：将就业数据导出为 Excel 文件
实现：使用 pandas + openpyxl 生成 xlsx 文件
调用：被 views/admin.py 的导出接口调用
===================================================
"""
import io
import pandas as pd
from app.models.student import EmploymentInfo


class ExportService:

    @staticmethod
    def export_employment_excel(college=None, status='approved'):
        """
        导出就业信息为 Excel
        参数：
          - college: 按学院筛选（None 则导出全部）
          - status: 按审核状态筛选
        返回：BytesIO 对象（Excel 文件流）
        """
        query = EmploymentInfo.query.filter_by(audit_status=status)
        if college:
            query = query.filter_by(college=college)

        records = query.all()

        data = [{
            '学号': r.student_id,
            '姓名': r.name,
            '性别': r.gender,
            '学院': r.college,
            '专业': r.major,
            '班级': r.class_name,
            '毕业年份': r.graduation_year,
            '就业状态': r.employ_status,
            '就业单位': r.company_name,
            '单位性质': r.company_type,
            '所属行业': r.industry,
            '职位': r.job_title,
            '就业省份': r.province,
            '就业城市': r.city,
            '薪资区间': r.salary_range,
            '专业对口': '是' if r.is_major_matched else '否',
            '审核状态': r.audit_status
        } for r in records]

        df = pd.DataFrame(data)

        # 写入 BytesIO（不落盘，直接返回给前端下载）
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='就业信息')
        output.seek(0)

        return output
