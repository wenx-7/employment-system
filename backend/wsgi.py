"""
===================================================
WSGI 启动入口
---------------------------------------------------
作用：Gunicorn/开发服务器的入口文件
调用：docker 中通过 gunicorn wsgi:app 启动
===================================================
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
