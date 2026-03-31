"""
分页功能测试脚本
用于测试前后端分页交互是否正常
"""
import requests

BASE_URL = 'http://localhost:5000/api'

# 先登录获取 token
def login():
    """登录获取管理员 token"""
    response = requests.post(f'{BASE_URL}/auth/login', json={
        'username': 'admin',
        'password': 'admin123'
    })
    
    if response.status_code == 200:
        data = response.json()
        if data.get('code') == 200:
            token = data['data']['token']
            print(f'✓ 登录成功，获取 token: {token[:50]}...')
            return token
    print(f'✗ 登录失败：{response.status_code}')
    return None

def test_pagination(token):
    """测试分页功能"""
    headers = {
        'Authorization': f'Bearer {token}'
    }
    
    print('\n' + '='*60)
    print('测试分页功能')
    print('='*60)
    
    # 测试第 1 页，每页 10 条
    print('\n【测试 1】请求第 1 页，每页 10 条')
    response = requests.get(f'{BASE_URL}/admin/users', 
                          headers=headers,
                          params={'page': 1, 'size': 10})
    
    if response.status_code == 200:
        data = response.json()
        if data.get('code') == 200:
            result = data['data']
            print(f'  总数：{result["total"]}')
            print(f'  页数：{result["pages"]}')
            print(f'  当前页：{result["current_page"]}')
            print(f'  返回条数：{len(result["items"])}')
            if result['items']:
                print(f'  第 1 条：{result["items"][0]["username"]} (ID: {result["items"][0]["id"]})')
                print(f'  最后 1 条：{result["items"][-1]["username"]} (ID: {result["items"][-1]["id"]})')
        else:
            print(f'✗ 请求失败：{data.get("msg")}')
    else:
        print(f'✗ HTTP 错误：{response.status_code}')
    
    # 测试第 2 页，每页 10 条
    print('\n【测试 2】请求第 2 页，每页 10 条')
    response = requests.get(f'{BASE_URL}/admin/users', 
                          headers=headers,
                          params={'page': 2, 'size': 10})
    
    if response.status_code == 200:
        data = response.json()
        if data.get('code') == 200:
            result = data['data']
            print(f'  总数：{result["total"]}')
            print(f'  页数：{result["pages"]}')
            print(f'  当前页：{result["current_page"]}')
            print(f'  返回条数：{len(result["items"])}')
            if result['items']:
                print(f'  第 1 条：{result["items"][0]["username"]} (ID: {result["items"][0]["id"]})')
                print(f'  最后 1 条：{result["items"][-1]["username"]} (ID: {result["items"][-1]["id"]})')
                
                # 验证是否与第 1 页重复
                print('\n【验证】检查是否与第 1 页数据重复')
                page1_response = requests.get(f'{BASE_URL}/admin/users', 
                                            headers=headers,
                                            params={'page': 1, 'size': 10})
                if page1_response.status_code == 200:
                    page1_data = page1_response.json()['data']
                    page1_ids = [item['id'] for item in page1_data['items']]
                    page2_ids = [item['id'] for item in result['items']]
                    
                    duplicate_ids = set(page1_ids) & set(page2_ids)
                    if duplicate_ids:
                        print(f'  ✗ 发现重复数据！重复的 ID: {duplicate_ids}')
                    else:
                        print(f'  ✓ 数据正常，无重复')
            else:
                print(f'  ⚠ 第 2 页没有数据（可能总数不足 20 条）')
        else:
            print(f'✗ 请求失败：{data.get("msg")}')
    else:
        print(f'✗ HTTP 错误：{response.status_code}')
    
    # 测试不同每页数量
    print('\n【测试 3】请求第 1 页，每页 5 条')
    response = requests.get(f'{BASE_URL}/admin/users', 
                          headers=headers,
                          params={'page': 1, 'size': 5})
    
    if response.status_code == 200:
        data = response.json()
        if data.get('code') == 200:
            result = data['data']
            print(f'  返回条数：{len(result["items"])}')
            if result['items']:
                print(f'  第 1 条：{result["items"][0]["username"]} (ID: {result["items"][0]["id"]})')
        else:
            print(f'✗ 请求失败：{data.get("msg")}')
    
    print('\n' + '='*60)
    print('测试完成')
    print('='*60)

if __name__ == '__main__':
    token = login()
    if token:
        test_pagination(token)
    else:
        print('\n请先确保后端服务已启动，并且 admin 账号可用')
