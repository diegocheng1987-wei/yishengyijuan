# 🚀 一生一卷系统 - Railway部署指南

## 为什么选择Railway?

✅ **完全免费** - 每月$5免费额度,足够个人使用
✅ **永久在线** - 无需保持电脑开机
✅ **真正公网地址** - 提供 `.up.railway.app` 域名
✅ **支持Python Flask** - 完美适配我们的项目
✅ **简单易用** - 10分钟完成部署
✅ **自动HTTPS** - 安全访问

---

## 📋 部署步骤

### 第一步: 准备GitHub账号

1. 如果没有GitHub账号,访问 https://github.com 注册
2. 登录GitHub

### 第二步: 上传项目到GitHub

#### 方法1: 使用GitHub Desktop(推荐新手)

1. 下载安装 GitHub Desktop: https://desktop.github.com/
2. 打开GitHub Desktop,登录你的GitHub账号
3. 点击 `File` → `Add local repository`
4. 选择项目文件夹: `c:\Users\41065\Desktop\智慧教育\一生一卷系统`
5. 点击 `Create a repository` 创建新仓库
6. 仓库名称: `yishengyijuan` (或其他名称)
7. 点击 `Create repository`
8. 点击 `Publish repository` 发布到GitHub

#### 方法2: 使用Git命令行(有经验用户)

```bash
# 进入项目目录
cd "c:\Users\41065\Desktop\智慧教育\一生一卷系统"

# 初始化Git仓库
git init

# 添加所有文件
git add .

# 提交更改
git commit -m "Initial commit: 一生一卷系统"

# 添加远程仓库(替换YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/yishengyijuan.git

# 推送到GitHub
git push -u origin main
```

### 第三步: 注册Railway账号

1. 访问 https://railway.app/
2. 点击 **"Start a New Project"**
3. 选择 **"Login with GitHub"**
4. 授权Railway访问你的GitHub账号

### 第四步: 部署项目

1. 登录后,点击 **"New Project"**
2. 选择 **"Deploy from GitHub repo"**
3. 选择你刚才上传的 `yishengyijuan` 仓库
4. Railway会自动检测到Python项目
5. 点击 **"Deploy Now"**

### 第五步: 配置环境变量(可选)

如果你的项目需要环境变量:

1. 在项目页面点击 **"Variables"** 标签
2. 添加环境变量,例如:
   - `FLASK_ENV` = `production`
   - `SECRET_KEY` = `your-secret-key`

### 第六步: 获取公网地址

1. 部署完成后(约2-3分钟)
2. 点击项目页面顶部的 **"Settings"**
3. 找到 **"Domains"** 部分
4. 点击 **"Generate Domain"**
5. 你会获得一个公网地址,例如:
   ```
   https://yishengyijuan-production-abc123.up.railway.app
   ```

### 第七步: 测试访问

在浏览器中访问你的公网地址:
```
https://你的域名.up.railway.app/
```

你应该能看到一生一卷系统的首页!

---

## 🔧 项目配置文件说明

我已经为你创建了以下配置文件:

### 1. `railway.json`
Railway部署配置,指定构建和启动命令

### 2. `Procfile`
告诉Railway如何启动应用

### 3. `runtime.txt`
指定Python版本(3.10.13)

### 4. `nixpacks.toml` (可选)
如果需要自定义构建配置

---

## ⚠️ 重要注意事项

### 1. 数据库配置
Railway免费版没有持久化存储,数据库会在重启后丢失。解决方案:
- 使用Railway提供的PostgreSQL或MySQL数据库(免费额度内)
- 或者使用外部数据库服务(如PlanetScale、Neon等)

### 2. 文件上传限制
免费版有存储限制,题库文件不要太大。建议:
- 将题库文件存储在外部存储服务
- 或者使用云数据库存储题目

### 3. 资源限制
免费额度:
- 每月$5额度
- 约500小时运行时间
- 对于个人演示和测试完全够用

### 4. 冷启动
如果应用长时间无访问,可能会休眠。首次访问可能需要10-20秒唤醒。

---

## 🎯 快速部署检查清单

- [ ] 已注册GitHub账号
- [ ] 已安装GitHub Desktop(可选)
- [ ] 已将项目上传到GitHub
- [ ] 已注册Railway账号
- [ ] 已连接GitHub到Railway
- [ ] 已创建新项目并选择仓库
- [ ] 等待部署完成
- [ ] 已生成公网域名
- [ ] 测试访问成功

---

## 🔍 常见问题解决

### 问题1: 部署失败
**解决方案:**
1. 查看 Railway 的 **"Deployments"** 标签
2. 点击失败的部署查看日志
3. 检查是否有依赖安装错误
4. 确保 `requirements.txt` 中所有依赖都存在

### 问题2: 应用无法访问
**解决方案:**
1. 检查端口配置: Flask应用必须监听 `0.0.0.0` 和 `$PORT`
2. 我已经在 `run.py` 中配置好了:
   ```python
   app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
   ```
3. 检查环境变量是否正确设置

### 问题3: 数据库错误
**解决方案:**
1. SQLite在Railway上可能有问题
2. 建议使用Railway提供的PostgreSQL:
   - 在项目页面点击 **"Add a Service"**
   - 选择 **"Database"** → **"PostgreSQL"**
   - Railway会自动设置 `DATABASE_URL` 环境变量
   - 修改代码使用PostgreSQL

### 问题4: 静态文件404
**解决方案:**
1. 确保静态文件路径正确
2. Flask配置中已设置:
   ```python
   app = Flask(__name__, static_folder='static')
   ```

---

## 📞 获取帮助

- Railway文档: https://docs.railway.app/
- Flask文档: https://flask.palletsprojects.com/
- GitHub帮助: https://docs.github.com/

---

## 🎉 完成!

部署成功后,你的公网访问地址为:
```
https://你的项目名-production-xxx.up.railway.app
```

**所有功能页面:**
- 首页: `https://你的域名.up.railway.app/`
- 题库管理: `https://你的域名.up.railway.app/question-bank`
- 学生画像: `https://你的域名.up.railway.app/student-profile`
- 试卷生成: `https://你的域名.up.railway.app/paper-generate`
- 分析评估: `https://你的域名.up.railway.app/paper-analysis`

**分享给他人:**
现在你可以将这个网址分享给任何人,他们都可以在公网访问你的系统!

---

## 💡 其他免费部署平台推荐

如果Railway额度用完,还可以尝试:

1. **Render.com** - https://render.com/
   - 免费,支持Python
   - 自动休眠(15分钟无访问)

2. **Fly.io** - https://fly.io/
   - 免费额度,支持Python
   - 需要命令行部署

3. **PythonAnywhere** - https://www.pythonanywhere.com/
   - 专门为Python设计
   - 免费版有限制

4. **Vercel** - https://vercel.com/
   - 主要用于前端,但也支持Python
   - 免费额度很大

---

**推荐优先级:** Railway > Render > PythonAnywhere > Fly.io
