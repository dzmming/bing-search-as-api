#!/usr/bin/env python3
"""
生成自签名SSL证书的脚本
"""

import os
import subprocess
import sys

def generate_with_openssl():
    """使用OpenSSL生成证书"""
    try:
        # 确保证书目录存在
        os.makedirs("certs", exist_ok=True)
        
        # 使用OpenSSL命令生成证书
        cmd = [
            "openssl", "req", "-x509", "-newkey", "rsa:4096",
            "-keyout", "certs/key.pem", "-out", "certs/cert.pem",
            "-days", "365", "-nodes",
            "-subj", "/C=US/ST=State/L=City/O=Development/CN=localhost"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ SSL证书生成成功!")
            print("📂 证书文件: certs/cert.pem")
            print("🔑 私钥文件: certs/key.pem")
            return True
        else:
            print(f"❌ OpenSSL命令失败: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("❌ 未找到OpenSSL命令")
        return False

def generate_with_python():
    """使用Python cryptography库生成证书"""
    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.hazmat.primitives import serialization
        import datetime
        import ipaddress
        
        # 生成私钥
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        
        # 创建证书主题
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "State"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "City"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Development"),
            x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
        ])
        
        # 创建证书
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.datetime.utcnow()
        ).not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                x509.DNSName("127.0.0.1"),
                x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
            ]),
            critical=False,
        ).sign(private_key, hashes.SHA256())
        
        # 确保证书目录存在
        os.makedirs("certs", exist_ok=True)
        
        # 写入私钥
        with open("certs/key.pem", "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ))
        
        # 写入证书
        with open("certs/cert.pem", "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        print("✅ SSL证书生成成功!")
        print("📂 证书文件: certs/cert.pem")
        print("🔑 私钥文件: certs/key.pem")
        return True
        
    except ImportError:
        print("❌ cryptography库未安装，请运行: pip install cryptography")
        return False
    except Exception as e:
        print(f"❌ 证书生成失败: {e}")
        return False

def main():
    """主函数"""
    print("🔐 生成SSL证书...")
    
    # 首先尝试使用OpenSSL
    if generate_with_openssl():
        return
    
    # 如果OpenSSL不可用，尝试使用Python
    print("⚠️  OpenSSL不可用，尝试使用Python生成证书...")
    if generate_with_python():
        return
    
    print("❌ 证书生成失败，请确保安装了cryptography库:")
    print("   pip install cryptography")

if __name__ == "__main__":
    main()
