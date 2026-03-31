"""
测试数据大屏 API 接口
验证填充的数据是否正确返回
"""
import requests
import json

BASE_URL = 'http://localhost:5000/api'

def login(username, password):
    """登录获取 token"""
    response = requests.post(f'{BASE_URL}/auth/login', json={
        'username': username,
        'password': password
    })
    
    if response.status_code == 200:
        data = response.json()
        if data.get('code') == 200:
            return data['data']['token']
    return None

def test_teacher_dashboard(token):
    """测试教师（就业办）数据大屏"""
    headers = {'Authorization': f'Bearer {token}'}
    
    print('\n' + '='*60)
    print('测试教师（就业办）数据大屏')
    print('='*60)
    
    # 测试 /all 接口
    print('\n【测试】获取所有图表数据...')
    response = requests.get(f'{BASE_URL}/chart/all', headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        if data.get('code') == 200:
            result = data['data']
            
            print(f'\n✓ 总览数据:')
            print(f'  总人数：{result["overview"]["total_graduates"]}')
            print(f'  已就业：{result["overview"]["signed_count"]}')
            print(f'  升学：{result["overview"]["studying_count"]}')
            print(f'  就业率：{result["overview"]["employment_rate"]}%')
            
            print(f'\n✓ 学院统计 ({len(result["college"])} 个学院):')
            for college in result['college'][:3]:
                print(f'  {college["college"]}: {college["total"]}人，就业率{college["rate"]}%')
            
            print(f'\n✓ 就业类型分布:')
            for item in result.get('employment_type', []):
                print(f'  {item["name"]}: {item["value"]}人')
            
            print(f'\n✓ 考公考研比 ({len(result.get("exam_prep", []))} 个学院):')
            for item in result.get('exam_prep', [])[:3]:
                print(f'  {item["name"]}: 考公{item["gov_prep"]}人，考研{item["post_prep"]}人')
            
            print(f'\n✓ 各学院平均薪资 ({len(result.get("college_salary", []))} 个学院):')
            for item in result.get('college_salary', [])[:3]:
                print(f'  {item["name"]}: {item["value"]}元')
            
            print(f'\n✓ 行业分布 ({len(result.get("industry", []))} 个行业):')
            for item in result.get('industry', [])[:3]:
                print(f'  {item["name"]}: {item["value"]}人')
            
            print(f'\n✓ 薪资分布 ({len(result.get("salary", []))} 个区间):')
            for item in result.get('salary', []):
                print(f'  {item["name"]}: {item["value"]}人')
            
            print(f'\n✓ 专业匹配度:')
            print(f'  匹配率：{result["match_rate"]["match_rate"]}%')
            
            print('\n' + '='*60)
            print('所有数据正常！')
            print('='*60)
        else:
            print(f'✗ 请求失败：{data.get("msg")}')
    else:
        print(f'✗ HTTP 错误：{response.status_code}')

if __name__ == '__main__':
    # 使用教师账号登录
    token = login('teacher001', '123456')
    
    if token:
        print('✓ 登录成功（教师账号）')
        test_teacher_dashboard(token)
    else:
        print('✗ 登录失败，请检查账号密码')
        print('教师账号：teacher001，密码：123456')
