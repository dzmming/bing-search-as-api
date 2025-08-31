#!/usr/bin/env python3
"""
HTTPS服务器启动脚本
"""

import uvicorn
import os
import ssl

def run_https_server():
    """运行HTTPS服务器"""
    
    # 证书文件路径
    cert_file = "certs/cert.pem"
    key_file = "certs/key.pem"
    
    # 检查证书文件是否存在
    if not os.path.exists(cert_file) or not os.path.exists(key_file):
        print("❌ SSL证书文件不存在，请先运行 python generate_cert.py 生成证书")
        return
    
    print("🚀 启动HTTPS服务器...")
    print("📋 API文档: https://127.0.0.1:8443/docs")
    print("🔍 搜索端点: https://127.0.0.1:8443/search?query=your_query")
    print("💚 健康检查: https://127.0.0.1:8443/health")
    print("⚠️  首次访问时浏览器会显示安全警告，这是正常的（自签名证书）")
    
    # 启动HTTPS服务器
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8443,  # HTTPS默认端口443，开发环境使用8443
        ssl_keyfile=key_file,
        ssl_certfile=cert_file,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    run_https_server()
