# ===== Flask 后端 Docker 镜像 =====
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制源码
COPY . .

# 暴露 5000 端口
EXPOSE 5000

# 使用 Gunicorn 启动（生产级 WSGI 服务器）
# workers=4 表示 4 个工作进程，适配中等并发
CMD ["gunicorn", "wsgi:app", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120"]
