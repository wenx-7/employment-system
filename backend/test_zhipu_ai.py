"""
智谱 AI 接口测试脚本
用于验证 AI 配置是否正确
"""
import requests
import json

# 智谱 AI 配置
API_KEY = "c6ec44f9ab554adfbfa68fcabab53b09.xICj5yRiWM1kJnUu"
API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MODEL = "glm-4"

def test_zhipu_ai():
    """测试智谱 AI 接口"""
    print("=" * 60)
    print("智谱 AI 接口测试")
    print("=" * 60)
    
    # 测试问题
    test_question = "请用一句话介绍你自己"
    
    messages = [
        {"role": "system", "content": "你是一个友好的 AI 助手"},
        {"role": "user", "content": test_question}
    ]
    
    try:
        print(f"\n正在调用智谱 AI 接口...")
        print(f"接口地址：{API_URL}")
        print(f"使用模型：{MODEL}")
        print(f"测试问题：{test_question}\n")
        
        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": MODEL,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 200
            },
            timeout=30
        )
        
        print(f"响应状态码：{response.status_code}\n")
        
        if response.status_code == 200:
            result = response.json()
            print("✓ 调用成功！")
            print(f"\n完整响应:\n{json.dumps(result, ensure_ascii=False, indent=2)}")
            print(f"\nAI 回复:\n{result['choices'][0]['message']['content']}")
            print("\n" + "=" * 60)
            print("测试通过！智谱 AI 接口配置正确 ✓")
            print("=" * 60)
            return True
        else:
            print(f"✗ 调用失败！")
            print(f"错误信息：{response.text}")
            return False
            
    except Exception as e:
        print(f"✗ 发生异常：{str(e)}")
        return False

if __name__ == "__main__":
    success = test_zhipu_ai()
    if not success:
        print("\n请检查:")
        print("1. API_KEY 是否正确")
        print("2. 网络连接是否正常")
        print("3. 智谱 AI 账户是否有可用额度")
