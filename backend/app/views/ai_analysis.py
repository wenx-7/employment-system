"""
===================================================
AI 智能分析 API 模块
---------------------------------------------------
作用：触发 AI 生成就业分析报告、AI 对话问答
实现：调用 ai_service，支持完整报告生成和实时对话
调用：前端 AIAssistant.vue 调用
===================================================
"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.utils.decorators import role_required
from app.utils.response import success, error
from app.services.ai_service import AIService

bp = Blueprint('ai', __name__)


@bp.route('/report', methods=['POST'])
@jwt_required()
@role_required('admin', 'department')
def generate_report():
    """
    POST /api/ai/report
    生成 AI 就业分析报告
    仅管理员和院系管理员可触发
    """
    try:
        result = AIService.generate_analysis()
        return success(result, 'AI 分析报告生成成功')
    except Exception as e:
        return error(f'报告生成失败：{str(e)}')


@bp.route('/chat', methods=['POST'])
@jwt_required()
def ai_chat():
    """
    POST /api/ai/chat
    AI 对话接口（所有角色可用）
    请求体：{"question": "当前就业率是多少？"}
    """
    data = request.get_json()
    question = data.get('question', '')
    if not question.strip():
        return error('请输入您的问题')

    try:
        answer = AIService.chat(question)
        return success({'answer': answer})
    except Exception as e:
        return error(f'AI 回复异常：{str(e)}')
