# 一生一卷系统 - PythonAnywhere部署指南

## 📋 部署步骤

### 第一步:注册PythonAnywhere账号

1. 访问 https://www.pythonanywhere.com/
2. 点击 **"Create a free account"**
3. 填写邮箱和密码,完成注册
4. 登录到控制台

### 第二步:上传项目文件

**方法1:使用Web界面上传(推荐新手)**

1. 登录后点击顶部 **"Files"** 标签
2. 点击 **"Upload a file"**
3. 将整个项目文件夹压缩为ZIP文件上传
4. 上传后点击ZIP文件右侧的 **"Unzip"** 解压

**方法2:使用Git(推荐有经验用户)**

1. 点击顶部 **"Consoles"** 标签
2. 点击 **"Bash console"** 打开终端
3. 如果项目在GitHub,运行:
```bash
git clone https://github.com/你的用户名/你的仓库.git
```

### 第三步:创建虚拟环境

1. 在Bash控制台运行:
```bash
cd 一生一卷系统
virtualenv venv --python=python3.10
source venv/bin/activate
pip install -r requirements.txt
```

### 第四步:配置Web应用

1. 点击顶部 **"Web"** 标签
2. 点击 **"Add a new web app"**
3. 选择域名(免费用户为: 用户名.pythonanywhere.com)
4. 选择 **"Manual configuration"**
5. 选择 **"Python 3.10"**

### 第五步:配置WSGI文件

1. 在Web标签页,找到 **"Code"** 部分
2. 点击 **"WSGI configuration file"** 链接
3. 删除所有内容,粘贴以下代码:

```python
import sys
import os

# 替换为你的实际用户名
project_home = '/home/你的用户名/一生一卷系统'
if project_home not in sys.path:
    sys.path.insert(0, project_home)
    sys.path.insert(0, os.path.join(project_home, 'app'))

from run import app as application

os.environ['FLASK_ENV'] = 'production'
```

4. **重要**:将 `你的用户名` 替换为你的PythonAnywhere用户名
5. 点击 **"Save"** 保存

### 第六步:配置虚拟环境路径

1. 回到Web标签页
2. 在 **"Virtualenv"** 部分
3. 输入: `/home/你的用户名/一生一卷系统/venv`
4. 点击勾号保存

### 第七步:配置静态文件

1. 在Web标签页找到 **"Static files"** 部分
2. 添加静态文件映射:
   - URL: `/static/`
   - Directory: `/home/你的用户名/一生一卷系统/app/static/`
3. 点击 **"Save"**

### 第八步:设置工作目录

1. 在Web标签页找到 **"Working directory"**
2. 设置为: `/home/你的用户名/一生一卷系统/app/`
3. 点击 **"Save"**

### 第九步:重启应用

1. 点击Web标签页顶部的 **"Reload"** 按钮
2. 访问: `https://你的用户名.pythonanywhere.com`

## ⚠️ 注意事项

### 1. 数据库配置
免费版使用SQLite,项目已配置好,无需修改。

### 2. 文件上传限制
免费版有存储限制,题库文件不要太大。

### 3. 工作时间限制
免费版每天只能运行一定时间,如果需要长期运行请升级付费版。

### 4. 跨域问题
项目已配置CORS,可以正常访问。

## 🔧 常见问题

### 问题1: 500错误
- 检查WSGI文件中的用户名是否正确
- 查看Error log(在Web标签页)

### 问题2: 模块找不到
- 确保虚拟环境路径正确
- 确保已安装所有依赖: `pip install -r requirements.txt`

### 问题3: 静态文件404
- 检查静态文件映射是否正确
- 确保路径末尾有斜杠

## 📞 获取帮助

- PythonAnywhere文档: https://help.pythonanywhere.com/
- Flask文档: https://flask.palletsprojects.com/

## 🎉 完成!

部署成功后,访问地址为:
```
https://你的用户名.pythonanywhere.com
```

功能页面:
- 题库管理: https://你的用户名.pythonanywhere.com/question-bank
- 学生画像: https://你的用户名.pythonanywhere.com/student-profile
- 试卷生成: https://你的用户名.pythonanywhere.com/paper-generate
- 分析评估: https://你的用户名.pythonanywhere.com/paper-analysis
