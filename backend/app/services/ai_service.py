"""
===================================================
AI 智能分析业务服务
---------------------------------------------------
作用：汇总就业数据，调用 AI 大模型生成分析报告
实现：
  1. 从数据库聚合关键指标
  2. 构造分析 Prompt
  3. 调用 AI API获取分析结果
  4. 若无 API Key 则使用本地规则引擎生成基础报告
调用：被 views/ai_analysis.py调用，前端 AIAssistant.vue 展示
===================================================
"""
import requests
import json
from flask import current_app
from app.services.chart_service import ChartService


class AIService:

    @staticmethod
    def generate_analysis():
        """
        生成 AI 分析报告
        流程：汇总数据 -> 构造 Prompt -> 调用 AI -> 返回报告
        """
        # ===== 1. 汇总就业数据 =====
        overview = ChartService.get_overview()
        industry = ChartService.get_industry_distribution()
        province = ChartService.get_province_distribution()
        salary = ChartService.get_salary_distribution()
        match_rate = ChartService.get_major_match_rate()
        college_stats = ChartService.get_college_stats()

        # 构造数据摘要
        data_summary = {
            'overview': overview,
            'top5_industry': industry[:5] if industry else [],
            'top5_province': province[:5] if province else [],
            'salary_distribution': salary,
            'major_match_rate': match_rate,
            'college_comparison': college_stats[:5] if college_stats else []
        }

        # ===== 2. 构造 AI 分析 Prompt =====
        prompt = AIService._build_prompt(data_summary)

        # ===== 3. 调用 AI API =====
        api_key = current_app.config.get('AI_API_KEY', '')
        if api_key:
            report = AIService._call_ai_api(prompt, api_key)
        else:
            # 无 API Key 时使用本地规则引擎
            report = AIService._local_analysis(data_summary)

        return {
            'data_summary': data_summary,
            'ai_report': report
        }

    @staticmethod
    def _build_prompt(summary):
        """构造发送给 AI 的分析请求 Prompt"""
        return f"""
你是楚雄师范学院的就业数据分析助手。请根据以下毕业生就业数据，生成一份专业的分析报告：

【总体数据】
- 毕业生总数：{summary['overview']['total_graduates']}人
- 就业率：{summary['overview']['employment_rate']}%
- 已签约：{summary['overview']['signed_count']}人
- 待就业：{summary['overview']['pending_count']}人

【行业分布 TOP5】
{json.dumps(summary['top5_industry'], ensure_ascii=False)}

【地域分布 TOP5】
{json.dumps(summary['top5_province'], ensure_ascii=False)}

【薪资分布】
{json.dumps(summary['salary_distribution'], ensure_ascii=False)}

【专业对口率】
{summary['major_match_rate']['match_rate']}%

请从以下方面进行分析：
1. 整体就业形势评价
2. 行业流向特点分析
3. 地域就业分布特征（重点关注云南省内外比例）
4. 薪资水平分析
5. 存在的问题与不足
6. 针对性改进建议

报告要求简洁专业，使用数据支撑论点，约 500 字。
"""

    @staticmethod
    def _call_ai_api(prompt, api_key):
        """
        调用 AI 大模型 API
        支持智谱 AI 等 OpenAI 兼容接口
        """
        try:
            api_url = current_app.config.get('AI_API_URL')
            model = current_app.config.get('AI_MODEL')
            
            current_app.logger.info(f'调用智谱 AI 接口：{api_url}')
            current_app.logger.info(f'使用模型：{model}')

            response = requests.post(
                api_url,
                headers={
                    'Authorization': f'Bearer {api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': model,
                    'messages': [
                        {'role': 'system',
                         'content': '你是一位专业的高校就业数据分析师。'},
                        {'role': 'user', 'content': prompt}
                    ],
                    'temperature': 0.7,
                    'max_tokens': 1500
                },
                timeout=30
            )
            
            current_app.logger.info(f'响应状态码：{response.status_code}')
            
            if response.status_code == 200:
                result = response.json()
                current_app.logger.info(f'AI 响应：{result}')
                return result['choices'][0]['message']['content']
            else:
                error_msg = f'AI 接口调用失败（{response.status_code}）：{response.text}'
                current_app.logger.error(error_msg)
                return f'AI 接口调用失败（{response.status_code}），已切换本地分析模式。'

        except Exception as e:
            error_msg = f'AI 接口连接异常：{str(e)}'
            current_app.logger.error(error_msg)
            return f'AI 接口连接异常：{str(e)}，已切换本地分析模式。'

    @staticmethod
    def _local_analysis(summary):
        """
        本地规则引擎分析（无 AI API 时的降级方案）
        基于简单规则生成基础分析报告
        """
        overview = summary['overview']
        rate = overview['employment_rate']

        # 就业率评级
        if rate >= 95:
            rate_comment = '就业率表现优秀，高于全国平均水平'
        elif rate >= 90:
            rate_comment = '就业率良好，处于正常区间'
        elif rate >= 80:
            rate_comment = '就业率一般，需要加强就业指导'
        else:
            rate_comment = '就业率偏低，需要重点关注并采取措施'

        # 行业分析
        top_industries = summary.get('top5_industry', [])
        industry_text = '、'.join(
            [f"{i['name']}({i['value']}人)" for i in top_industries[:3]]
        ) if top_industries else '暂无数据'

        # 地域分析
        top_provinces = summary.get('top5_province', [])
        province_text = '、'.join(
            [f"{p['name']}({p['value']}人)" for p in top_provinces[:3]]
        ) if top_provinces else '暂无数据'

        # 专业匹配
        match = summary.get('major_match_rate', {})
        match_text = f"{match.get('match_rate', 0)}%"

        report = f"""
楚雄师范学院毕业生就业分析报告（AI 助手生成）

一、整体就业形势
当前就业率为{rate}%，{rate_comment}。
毕业生总数{overview['total_graduates']}人，
已签约{overview['signed_count']}人，
待就业{overview['pending_count']}人。

二、行业分布特点
毕业生主要流向行业为：{industry_text}。
建议学校加强与重点行业企业的校企合作。

三、地域就业分布
主要就业地区为：{province_text}。
建议关注省外就业渠道拓展，同时服务好省内就业主市场。

四、薪资与专业匹配
专业对口率为{match_text}，
建议各院系结合市场需求优化课程设置。

五、改进建议
1. 加强就业指导课程和求职技能培训
2. 拓展校企合作渠道，增加实习岗位
3. 重点帮扶待就业学生，建立一对一帮扶机制
4. 关注薪资较低群体，提升核心就业竞争力
"""
        return report.strip()

    @staticmethod
    def chat(question, context=None):
        """
        AI 对话接口（用户自由提问）
        支持基于就业数据的智能问答
        """
        api_key = current_app.config.get('AI_API_KEY', '')

        # 获取实时数据作为上下文
        overview = ChartService.get_overview()

        system_prompt = f"""
你是楚雄师范学院就业信息管理系统的 AI 助手。
当前就业数据概况：
- 毕业生总数：{overview['total_graduates']}人
- 就业率：{overview['employment_rate']}%
- 已签约：{overview['signed_count']}人
请基于以上数据回答用户关于就业方面的问题。
"""

        if api_key:
            try:
                api_url = current_app.config.get('AI_API_URL')
                model = current_app.config.get('AI_MODEL')
                
                current_app.logger.info(f'AI 对话请求：{question}')
                
                response = requests.post(
                    api_url,
                    headers={
                        'Authorization': f'Bearer {api_key}',
                        'Content-Type': 'application/json'
                    },
                    json={
                        'model': model,
                        'messages': [
                            {'role': 'system', 'content': system_prompt},
                            {'role': 'user', 'content': question}
                        ],
                        'temperature': 0.7,
                        'max_tokens': 800
                    },
                    timeout=30
                )
                
                current_app.logger.info(f'AI 对话响应状态码：{response.status_code}')
                
                if response.status_code == 200:
                    result = response.json()
                    current_app.logger.info(f'AI 对话响应：{result}')
                    return result['choices'][0]['message']['content']
                else:
                    current_app.logger.error(f'AI 对话失败：{response.text}')
            except Exception as e:
                current_app.logger.error(f'AI 对话异常：{str(e)}')

        return (f"当前就业率为{overview['employment_rate']}%，"
                f"共{overview['total_graduates']}名毕业生。"
                f"如需更详细的分析，请配置 AI 接口密钥。")
