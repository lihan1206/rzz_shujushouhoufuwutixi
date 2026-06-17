# 数据售后服务体系系统

软著申请材料管理与提交跟踪 Web 平台，帮助用户高效完成软著申请材料的整理与提交。

## 功能概览

- 项目管理：软件项目信息的增删改查
- 材料上传：源码包、用户手册、界面截图等文件管理
- 文档生成：自动生成登记申请表、软件说明书、用户手册
- 材料审核：管理员审核材料完整性
- 一键打包：所有材料打包为ZIP压缩包
- 提交跟踪：记录提交时间和受理状态
- 数据统计：多维度统计图表和Excel报表导出
- 系统管理：用户管理和操作日志

## 技术栈

- 前端：Vue 3 + Element Plus + ECharts + Vite
- 后端：Flask + SQLAlchemy + SQLite
- 文档：python-docx + reportlab + openpyxl

## 部署说明

### 环境要求

- Python 3.9+
- Node.js 16+

### 后端部署

```bash
cd backend
pip install -r requirements.txt
python run.py
```

后端默认运行在 http://127.0.0.1:5000

### 前端部署

```bash
cd frontend
npm install
npm run dev
```

前端开发服务器运行在 http://127.0.0.1:5173

### 生产部署

```bash
cd frontend
npm run build
```

将 dist 目录中的文件部署到 Web 服务器，后端通过反向代理访问。

## 默认账号

- 用户名：admin
- 密码：admin123

首次登录后请及时修改密码。

## 目录结构

```
├── backend/           后端Flask应用
│   ├── app/
│   │   ├── api/       REST API路由
│   │   ├── models/    数据模型
│   │   ├── services/  业务服务
│   │   └── utils/     工具函数
│   ├── uploads/       上传文件存储
│   ├── generated/     生成文档存储
│   └── run.py         启动脚本
├── frontend/          前端Vue应用
│   ├── src/
│   │   ├── api/       接口封装
│   │   ├── views/     页面组件
│   │   ├── router/    路由配置
│   │   └── store/     状态管理
│   └── vite.config.js
└── README.md
```
