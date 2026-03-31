"""
===================================================
可视化数据 API 模块
---------------------------------------------------
作用：为 ECharts 大屏提供所有图表数据
实现：调用 chart_service 汇总数据，返回 JSON
调用：前端 Dashboard.vue 中各图表组件通过 chart.js 请求
===================================================
"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.chart_service import ChartService
from app.utils.response import success
from functools import lru_cache
import time
from app.models.user import User

bp = Blueprint('chart', __name__)

# 简单的内存缓存
data_cache = {}
CACHE_DURATION = 300  # 5 分钟缓存


def get_cached_data(key, data_func):
    """获取缓存数据，如果过期则重新生成"""
    current_time = time.time()
    
    # 检查缓存是否存在且未过期
    if key in data_cache:
        cached_time, cached_data = data_cache[key]
        if current_time - cached_time < CACHE_DURATION:
            return cached_data
    
    # 缓存过期或不存在，重新生成
    fresh_data = data_func()
    data_cache[key] = (current_time, fresh_data)
    return fresh_data


def clear_cache():
    """清除所有缓存"""
    data_cache.clear()


@bp.route('/overview', methods=['GET'])
@jwt_required()
def overview():
    """GET /api/chart/overview  总览统计数据"""
    return success(ChartService.get_overview())


@bp.route('/province', methods=['GET'])
@jwt_required()
def province():
    """GET /api/chart/province  省份分布（地图）"""
    return success(ChartService.get_province_distribution())


@bp.route('/industry', methods=['GET'])
@jwt_required()
def industry():
    """GET /api/chart/industry  行业分布（柱状图）"""
    return success(ChartService.get_industry_distribution())


@bp.route('/salary', methods=['GET'])
@jwt_required()
def salary():
    """GET /api/chart/salary  薪资分布（饼图）"""
    return success(ChartService.get_salary_distribution())


@bp.route('/college', methods=['GET'])
@jwt_required()
def college():
    """GET /api/chart/college  各学院就业率"""
    return success(ChartService.get_college_stats())


@bp.route('/match-rate', methods=['GET'])
@jwt_required()
def match_rate():
    """GET /api/chart/match-rate  专业匹配度"""
    return success(ChartService.get_major_match_rate())


@bp.route('/trend', methods=['GET'])
@jwt_required()
def trend():
    """GET /api/chart/trend  就业趋势（折线图）"""
    return success(ChartService.get_employment_trend())


@bp.route('/all', methods=['GET'])
@jwt_required()
def all_charts():
    """
    GET /api/chart/all
    一次性返回所有图表数据（大屏首次加载用，减少请求次数）
    使用缓存优化性能
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    def fetch_all_data():
        # 根据用户角色返回不同的数据范围
        data = {
            'overview': ChartService.get_overview_for_user(user),
            'province': ChartService.get_province_distribution_for_user(user),
            'industry': ChartService.get_industry_distribution_for_user(user),
            'salary': ChartService.get_salary_distribution_for_user(user),
            'college': ChartService.get_college_stats_for_user(user),
            'match_rate': ChartService.get_major_match_rate_for_user(user),
            'trend': ChartService.get_employment_trend_for_user(user)
        }
        
        # 为教师角色添加额外数据
        if user and user.role.name == 'teacher':
            data['employment_type'] = ChartService.get_employment_type_distribution()
            data['exam_prep'] = ChartService.get_exam_prep_distribution()
            data['college_salary'] = ChartService.get_college_salary_stats()
        
        return data
    
    return success(get_cached_data('all_charts', fetch_all_data))


@bp.route('/refresh', methods=['POST'])
@jwt_required()
def refresh_cache():
    """POST /api/chart/refresh  强制刷新缓存"""
    clear_cache()
    return success({'message': '缓存已刷新'})
