#!/usr/bin/env python3
"""
测试citations功能的脚本
"""

import requests
import json
import urllib3

# 忽略SSL警告（仅用于开发环境的自签名证书）
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def test_search_with_citations():
    """测试搜索API的citations功能"""
    
    # API端点
    base_url = "https://127.0.0.1:8443"
    
    # 测试查询
    test_queries = [
        "What is the latest news about artificial intelligence?",
        "Python programming best practices 2024",
        "Microsoft Azure AI services overview"
    ]
    
    print("🔍 测试搜索API的Citations功能\n")
    
    for i, query in enumerate(test_queries, 1):
        print(f"📋 测试 {i}: {query}")
        print("-" * 50)
        
        try:
            # 发送搜索请求
            response = requests.get(
                f"{base_url}/search",
                params={"query": query},
                verify=False,  # 忽略SSL证书验证（仅用于开发环境）
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                print(f"✅ 状态: {data.get('status', 'unknown')}")
                print(f"📝 查询: {data.get('query', 'N/A')}")
                print(f"💬 响应: {data.get('response', 'N/A')[:200]}...")
                
                # 显示citations
                citations = data.get('citations', [])
                print(f"🔗 Citations数量: {len(citations)}")
                
                if citations:
                    print("📚 Citation URLs:")
                    for j, citation in enumerate(citations, 1):
                        print(f"   {j}. {citation}")
                else:
                    print("   无citations")
                
                print(f"🆔 Thread ID: {data.get('thread_id', 'N/A')}")
                print(f"🤖 Agent ID: {data.get('agent_id', 'N/A')}")
                
            else:
                print(f"❌ 请求失败: HTTP {response.status_code}")
                print(f"错误详情: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ 网络错误: {e}")
        except Exception as e:
            print(f"❌ 未知错误: {e}")
        
        print("\n" + "="*70 + "\n")

def test_health_check():
    """测试健康检查端点"""
    
    base_url = "https://127.0.0.1:8443"
    
    print("💚 测试健康检查端点")
    print("-" * 30)
    
    try:
        response = requests.get(
            f"{base_url}/health",
            verify=False,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 服务状态: {data.get('status', 'unknown')}")
            print(f"🤖 Agent初始化: {data.get('agent_initialized', False)}")
            print(f"🔗 项目客户端初始化: {data.get('project_client_initialized', False)}")
            print(f"🆔 Agent ID: {data.get('agent_id', 'N/A')}")
        else:
            print(f"❌ 健康检查失败: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ 健康检查错误: {e}")
    
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    # 先检查服务健康状态
    test_health_check()
    
    # 然后测试搜索功能
    test_search_with_citations()
