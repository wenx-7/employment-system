"""
===================================================
统一 API 响应格式
---------------------------------------------------
作用：确保所有 API 返回格式一致，前端易于处理
实现：封装 success/error 两种响应函数
调用：被所有 views 层的 API 接口调用
===================================================
"""
from flask import jsonify


def success(data=None, message='操作成功', code=200):
    """成功响应"""
    return jsonify({
        'success': True,
        'code': code,
        'message': message,
        'data': data
    }), code


def error(message='操作失败', code=400, data=None):
    """错误响应"""
    return jsonify({
        'success': False,
        'code': code,
        'message': message,
        'data': data
    }), code
