# 毕业生就业管理系统 - 运行指南

## 🚀 快速启动（开发环境）

### 前置要求

1. **Python 3.8+** ✅ 已安装 (Python 3.8.10)
2. **Node.js 18+** ⚠️ 需要安装
3. **MySQL 8.0+** ⚠️ 需要安装和配置

---

## 📦 方式一：使用 Docker（推荐，最简单）

### 前提条件
- 安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)

### 启动步骤

```bash
# 1. 进入项目根目录
cd employment-system

# 2. 一键启动所有服务
docker-compose up -d --build

# 3. 查看运行日志
docker-compose logs -f

# 4. 访问系统
浏览器打开：http://localhost
```

### 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 学生 | student1 | 123456 |
| 辅导员 | counselor1 | 123456 |
| 院系管理员 | department1 | 123456 |
| 超级管理员 | admin | admin123 |

### 停止服务

```bash
docker-compose down
```

---

## 💻 方式二：本地开发环境

### 1. 安装 MySQL 8.0

下载地址：https://dev.mysql.com/downloads/mysql/

安装后创建数据库：

```sql
CREATE DATABASE employment_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 修改数据库配置

编辑 `backend/.env` 文件：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=employment_db
MYSQL_USER=root
MYSQL_PASSWORD=你的 MySQL 密码
```

### 3. 启动后端

```bash
# 进入后端目录
cd backend

# 激活虚拟环境（如果还没有创建）
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# 安装依赖（已完成）✅
pip install -r requirements.txt

# 启动 Flask 开发服务器
python wsgi.py
```

后端将在 http://localhost:5000 启动

### 4. 安装 Node.js

下载地址：https://nodejs.org/ (建议下载 LTS 版本 18+)

### 5. 启动前端

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端将在 http://localhost:5173 启动

---

## 🧪 测试系统

### API 测试

使用 Postman 或 curl 测试后端接口：

```bash
# 测试登录接口
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"student1","password":"123456"}'
```

### 功能测试清单

#### 学生端功能
- [ ] 注册新账号
- [ ] 登录系统
- [ ] 填写就业信息表单
- [ ] 保存草稿
- [ ] 提交审核
- [ ] 查看审核进度

#### 辅导员端功能
- [ ] 查看待审核列表
- [ ] 审核学生就业信息（通过/退回）
- [ ] 查看审核详情

#### 院系管理员端功能
- [ ] 查看终审列表
- [ ] 进行终审操作
- [ ] 查看院系统计数据

#### 管理员端功能
- [ ] 用户管理（增删改查）
- [ ] 查看操作日志
- [ ] 系统配置（AI 参数设置）

#### AI 智能分析
- [ ] 生成 AI 分析报告
- [ ] AI 问答对话

#### 数据大屏
- [ ] 查看就业率仪表盘
- [ ] 查看中国地图热力图
- [ ] 查看行业分布柱状图
- [ ] 查看薪资分布饼图
- [ ] 查看就业趋势折线图

---

## 🔧 常见问题

### 1. 数据库连接失败

确保 MySQL 服务已启动：

```bash
# Windows
net start MySQL80

# Linux
sudo systemctl start mysql
```

### 2. 端口被占用

修改 `backend/.env` 中的端口：

```env
MYSQL_PORT=3307  # 改为其他可用端口
```

### 3. 前端跨域问题

确保 `vite.config.js` 中配置了代理：

```javascript
server: {
  proxy: {
    '/api': 'http://localhost:5000'
  }
}
```

### 4. Python 依赖安装失败

升级 pip：

```bash
python -m pip install --upgrade pip
```

### 5. Node.js 版本不兼容

确保 Node.js >= 18：

```bash
node --version  # 应该显示 v18.x.x 或更高
```

---

## 📊 数据库初始化

系统首次启动时会自动：
1. 创建所有数据表
2. 插入默认管理员账号
3. 加载数据字典
4. 生成示例学生数据

如果需要重置数据库：

```sql
DROP DATABASE employment_db;
CREATE DATABASE employment_db CHARACTER SET utf8mb4;
-- 重启后端服务
```

---

## 🎯 下一步

系统运行成功后：

1. **访问数据大屏**: http://localhost:5173/dashboard
2. **登录系统**: http://localhost:5173/login
3. **测试完整流程**:
   - 学生填报 → 提交审核
   - 辅导员初审 → 院系终审
   - 查看数据统计 → AI 智能分析

---

## 📞 技术支持

如有问题，请检查：
- 后端日志：终端输出
- 前端控制台：浏览器 F12 Developer Tools
- 数据库状态：MySQL Workbench 或其他客户端工具
