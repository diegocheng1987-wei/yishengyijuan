# Railway 快速部署指南

## 🚀 3分钟完成部署

### 第一步：上传代码到GitHub（2分钟）

1. **创建GitHub仓库**
   - 访问：https://github.com/new
   - 仓库名称：`yishengyijuan`
   - 选择：Public（公开）
   - 点击：Create repository

2. **上传代码**
   - 使用GitHub Desktop或Git命令：
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/yishengyijuan.git
   git push -u origin main
   ```

### 第二步：部署到Railway（1分钟）

1. **访问Railway**
   - 打开：https://railway.app
   - 点击：Start with GitHub
   - 授权GitHub登录

2. **创建项目**
   - 点击：New Project
   - 选择：Deploy from GitHub repo
   - 选择仓库：`yishengyijuan`
   - 点击：Deploy Now

3. **等待部署**
   - Railway会自动检测Flask项目
   - 自动安装依赖
   - 自动启动服务
   - 约1-2分钟完成

### 第三步：获得公网地址

- 部署完成后，Railway会自动分配域名
- 格式：`https://yishengyijuan-production.up.railway.app`
- 点击域名即可访问

---

## ✅ 部署完成！

### 访问地址：
- 主页：`https://your-app.up.railway.app/`
- 题库管理：`https://your-app.up.railway.app/question-bank`
- 学生画像：`https://your-app.up.railway.app/student-profile`
- 试卷生成：`https://your-app.up.railway.app/paper-generate`
- 分析评估：`https://your-app.up.railway.app/paper-analysis`

---

## 🔧 Railway优势

- ✅ 免费额度充足（每月500小时）
- ✅ 自动HTTPS
- ✅ 自动从GitHub部署
- ✅ 支持自定义域名
- ✅ 实时日志查看
- ✅ 自动重启

---

## 📞 需要帮助？

如果遇到问题，请提供错误信息，我会立即协助解决！
