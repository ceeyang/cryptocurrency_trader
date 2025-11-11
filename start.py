#!/usr/bin/env python3
"""
一键启动脚本
启动所有服务（后端API服务器 + 前端开发服务器）
"""
import sys
import subprocess
import signal
import os
import time
import threading
from pathlib import Path

# 全局变量，用于存储子进程
processes = []

def signal_handler(sig, frame):
    """处理退出信号"""
    print('\n正在关闭服务...')
    for proc in processes:
        try:
            proc.terminate()
            proc.wait(timeout=5)
        except:
            proc.kill()
    sys.exit(0)

def check_frontend_build():
    """检查前端是否已构建"""
    project_root = Path(__file__).parent
    frontend_dist = project_root / "frontend" / "dist"
    return frontend_dist.exists() and (frontend_dist / "index.html").exists()

def check_node_modules():
    """检查前端依赖是否已安装"""
    project_root = Path(__file__).parent
    frontend_node_modules = project_root / "frontend" / "node_modules"
    return frontend_node_modules.exists()

def start_backend():
    """启动后端服务器"""
    try:
        import uvicorn
        uvicorn.run(
            "backend.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"\n❌ 后端启动失败: {e}")

def start_frontend_dev():
    """启动前端开发服务器"""
    project_root = Path(__file__).parent
    frontend_dir = project_root / "frontend"
    
    # 检查是否安装了依赖
    if not check_node_modules():
        print("⚠️  前端依赖未安装，正在安装...")
        print("   这可能需要几分钟时间，请耐心等待...")
        install_process = subprocess.Popen(
            ["npm", "install"],
            cwd=str(frontend_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        install_process.wait()
        if install_process.returncode != 0:
            print("❌ 前端依赖安装失败")
            print("   请手动运行: cd frontend && npm install")
            return None
    
    # 启动开发服务器
    try:
        proc = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=str(frontend_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        processes.append(proc)
        
        # 实时输出前端日志
        def log_output():
            for line in proc.stdout:
                print(f"[前端] {line.rstrip()}")
        
        thread = threading.Thread(target=log_output, daemon=True)
        thread.start()
        
        return proc
    except Exception as e:
        print(f"❌ 前端启动失败: {e}")
        return None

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
    
    # 检查后端依赖
    print("📦 检查后端依赖...")
    try:
        import fastapi
        import uvicorn
        print("✅ 后端依赖检查通过")
    except ImportError as e:
        print(f"❌ 缺少后端依赖: {e}")
        print("   请运行: pip install -r requirements.txt")
        sys.exit(1)
    
    # 检查前端
    print()
    print("📦 检查前端...")
    frontend_built = check_frontend_build()
    frontend_deps_installed = check_node_modules()
    
    if frontend_built:
        print("✅ 前端已构建（使用生产版本）")
        print("   - 前端将通过后端服务器提供: http://localhost:8000")
    elif frontend_deps_installed:
        print("✅ 前端依赖已安装")
        print("   - 将启动前端开发服务器: http://localhost:3000")
    else:
        print("⚠️  前端未构建且依赖未安装")
        print("   - 将尝试自动安装依赖并启动开发服务器")
    
    print()
    print("🌐 启动服务...")
    print("   - 后端API: http://localhost:8000")
    print("   - API文档: http://localhost:8000/docs")
    
    if not frontend_built:
        print("   - 前端开发服务器: http://localhost:3000")
        print("   - 前端将代理到后端API")
    
    print()
    print("💡 提示:")
    if not frontend_built:
        print("   - 开发模式：前端和后端分别运行，支持热重载")
        print("   - 生产模式：运行 'cd frontend && npm run build' 构建前端")
    else:
        print("   - 当前使用生产构建的前端")
        print("   - 如需开发模式，删除 frontend/dist 目录后重启")
    
    print()
    print("按 Ctrl+C 停止所有服务")
    print("=" * 60)
    print()
    
    # 启动前端开发服务器（如果未构建）
    frontend_proc = None
    if not frontend_built:
        print("🚀 启动前端开发服务器...")
        frontend_proc = start_frontend_dev()
        if frontend_proc:
            print("✅ 前端开发服务器已启动")
            time.sleep(2)  # 等待前端服务器启动
        else:
            print("⚠️  前端开发服务器启动失败，将仅启动后端")
        print()
    
    # 启动后端服务器
    print("🚀 启动后端API服务器...")
    try:
        start_backend()
    except KeyboardInterrupt:
        print("\n服务已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

