#!/usr/bin/env python3
"""
Azure认证诊断脚本
检查环境变量和认证配置
"""

import os
from azure.identity import DefaultAzureCredential, ManagedIdentityCredential, ClientSecretCredential

def check_environment_variables():
    """检查Azure相关的环境变量"""
    print("🔍 检查环境变量...")
    print("=" * 50)
    
    required_vars = {
        "项目配置": {
            "PROJECT_ENDPOINT_ENV": os.environ.get("PROJECT_ENDPOINT_ENV"),
            "BING_CONNECTION_NAME_ENV": os.environ.get("BING_CONNECTION_NAME_ENV"),
            "AZURE_OPENAI_MODEL_NAME": os.environ.get("AZURE_OPENAI_MODEL_NAME"),
        },
        "认证配置": {
            "AZURE_CLIENT_ID": os.environ.get("AZURE_CLIENT_ID"),
            "AZURE_CLIENT_SECRET": os.environ.get("AZURE_CLIENT_SECRET"),
            "AZURE_TENANT_ID": os.environ.get("AZURE_TENANT_ID"),
            "AZURE_USERPRIN_CLIENT_ID": os.environ.get("AZURE_USERPRIN_CLIENT_ID"),
        },
        "其他Azure变量": {
            "AZURE_SUBSCRIPTION_ID": os.environ.get("AZURE_SUBSCRIPTION_ID"),
            "AZURE_RESOURCE_GROUP": os.environ.get("AZURE_RESOURCE_GROUP"),
        }
    }
    
    for category, vars_dict in required_vars.items():
        print(f"\n📋 {category}:")
        for var_name, var_value in vars_dict.items():
            status = "✅" if var_value else "❌"
            masked_value = "***" if var_value and "SECRET" in var_name else (var_value[:20] + "..." if var_value and len(var_value) > 20 else var_value)
            print(f"   {status} {var_name}: {masked_value or 'Not set'}")

def test_credentials():
    """测试不同的认证方法"""
    print("\n🔐 测试认证方法...")
    print("=" * 50)
    
    # Test 1: Service Principal
    client_id = os.environ.get("AZURE_CLIENT_ID")
    client_secret = os.environ.get("AZURE_CLIENT_SECRET")
    tenant_id = os.environ.get("AZURE_TENANT_ID")
    
    if client_id and client_secret and tenant_id:
        print("\n1️⃣ 测试Service Principal认证...")
        try:
            credential = ClientSecretCredential(
                tenant_id=tenant_id,
                client_id=client_id,
                client_secret=client_secret
            )
            token = credential.get_token("https://management.azure.com/.default")
            print("   ✅ Service Principal认证成功")
            print(f"   🕒 Token过期时间: {token.expires_on}")
        except Exception as e:
            print(f"   ❌ Service Principal认证失败: {e}")
    else:
        print("\n1️⃣ 跳过Service Principal测试（缺少环境变量）")
    
    # Test 2: Managed Identity
    managed_identity_client_id = os.environ.get("AZURE_USERPRIN_CLIENT_ID")
    if managed_identity_client_id:
        print("\n2️⃣ 测试Managed Identity认证...")
        try:
            credential = ManagedIdentityCredential(client_id=managed_identity_client_id)
            token = credential.get_token("https://management.azure.com/.default")
            print("   ✅ Managed Identity认证成功")
            print(f"   🕒 Token过期时间: {token.expires_on}")
        except Exception as e:
            print(f"   ❌ Managed Identity认证失败: {e}")
    else:
        print("\n2️⃣ 跳过Managed Identity测试（缺少AZURE_USERPRIN_CLIENT_ID）")
    
    # Test 3: DefaultAzureCredential
    print("\n3️⃣ 测试DefaultAzureCredential认证...")
    try:
        credential = DefaultAzureCredential(
            exclude_shared_token_cache=True,
            exclude_visual_studio_code_credential=True,
            exclude_interactive_browser_credential=True
        )
        token = credential.get_token("https://management.azure.com/.default")
        print("   ✅ DefaultAzureCredential认证成功")
        print(f"   🕒 Token过期时间: {token.expires_on}")
    except Exception as e:
        print(f"   ❌ DefaultAzureCredential认证失败: {e}")

def provide_recommendations():
    """提供认证配置建议"""
    print("\n💡 认证配置建议...")
    print("=" * 50)
    
    client_id = os.environ.get("AZURE_CLIENT_ID")
    client_secret = os.environ.get("AZURE_CLIENT_SECRET")
    tenant_id = os.environ.get("AZURE_TENANT_ID")
    managed_identity_id = os.environ.get("AZURE_USERPRIN_CLIENT_ID")
    
    if not any([client_id, managed_identity_id]):
        print("""
🚨 未找到有效的认证配置！

🏭 生产环境推荐：
1. 使用Service Principal:
   set AZURE_CLIENT_ID=<your-app-id>
   set AZURE_CLIENT_SECRET=<your-secret>
   set AZURE_TENANT_ID=<your-tenant-id>

☁️ Azure App Service推荐：
2. 使用Managed Identity:
   set AZURE_USERPRIN_CLIENT_ID=<managed-identity-client-id>

🖥️ 本地开发：
3. 使用Azure CLI:
   az login
   然后移除exclude选项
""")
    elif client_id and client_secret and tenant_id:
        print("✅ 检测到Service Principal配置（推荐用于生产环境）")
    elif managed_identity_id:
        print("✅ 检测到Managed Identity配置（推荐用于Azure App Service）")
    
    # 检查必需的项目变量
    project_endpoint = os.environ.get("PROJECT_ENDPOINT_ENV")
    bing_connection = os.environ.get("BING_CONNECTION_NAME_ENV")
    model_name = os.environ.get("AZURE_OPENAI_MODEL_NAME")
    
    missing_project_vars = []
    if not project_endpoint:
        missing_project_vars.append("PROJECT_ENDPOINT_ENV")
    if not bing_connection:
        missing_project_vars.append("BING_CONNECTION_NAME_ENV")
    if not model_name:
        missing_project_vars.append("AZURE_OPENAI_MODEL_NAME")
    
    if missing_project_vars:
        print(f"\n⚠️ 缺少项目配置变量: {', '.join(missing_project_vars)}")

def main():
    print("🔧 Azure认证诊断工具")
    print("=" * 50)
    
    check_environment_variables()
    test_credentials()
    provide_recommendations()
    
    print("\n✨ 诊断完成！")

if __name__ == "__main__":
    main()
