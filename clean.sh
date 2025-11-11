#!/bin/bash
# 清理脚本 - 清理Python缓存文件和临时文件

echo "🧹 开始清理项目..."

# 清理 __pycache__ 目录
echo "清理 __pycache__ 目录..."
find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true

# 清理 .pyc 文件
echo "清理 .pyc 文件..."
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "*.pyo" -delete 2>/dev/null || true

# 清理 .DS_Store 文件（macOS）
echo "清理 .DS_Store 文件..."
find . -name ".DS_Store" -delete 2>/dev/null || true

# 清理 pytest 缓存
echo "清理 pytest 缓存..."
find . -type d -name ".pytest_cache" -exec rm -r {} + 2>/dev/null || true

# 清理 coverage 文件
echo "清理 coverage 文件..."
find . -name ".coverage" -delete 2>/dev/null || true
find . -type d -name "htmlcov" -exec rm -r {} + 2>/dev/null || true

echo "✅ 清理完成！"

