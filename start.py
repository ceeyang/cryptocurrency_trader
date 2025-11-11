#!/usr/bin/env python3
"""
一键启动脚本
启动所有服务（后端API服务器）
"""
import sys
import subprocess
import signal
import os
from pathlib import Path

def signal_handler(sig, frame):
    """处理退出信号"""
    print('\n正在关闭服务...')
    sys.exit(0)

def main():
    """主函数"""
    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 获取项目根目录
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    print("=" * 60)
    print("🚀 加密货币量化交易机器人 - 启动服务")
    print("=" * 60)
    print()
    
    # 检查依赖
    print("📦 检查依赖...")
    try:
        import fastapi
        import uvicorn
        print("✅ 依赖检查通过")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        sys.exit(1)
    
    print()
    print("🌐 启动后端API服务器...")
    print("   - 访问地址: http://localhost:8000")
    print("   - Web界面: http://localhost:8000/")
    print("   - API文档: http://localhost:8000/docs")
    print()
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    print()
    
    # 启动后端服务器
    try:
        # 使用uvicorn启动
        import uvicorn
        uvicorn.run(
            "backend.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,  # 开发模式，自动重载
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n服务已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

