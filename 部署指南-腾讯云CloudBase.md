# 🚀 一生一卷系统 - 腾讯云CloudBase部署指南

## 📋 前置准备

### 1. 注册腾讯云账号

访问：https://cloud.tencent.com
- 使用微信扫码登录（最方便）
- 或使用手机号注册
- 完成实名认证（必须）

### 2. 开通CloudBase服务

1. 访问CloudBase控制台：
   ```
   https://console.cloud.tencent.com/tcb
   ```

2. 点击"立即开通"或"新建环境"

3. 选择计费模式：
   - **推荐：按量计费**（有免费额度）
   - 每月免费额度：数据库450万读操作、并发1万次等

4. 填写环境信息：
   - 环境名称：`yishengyijuan`（或其他名称）
   - 地域：选择"广州"或"上海"（延迟低）
   - 环境类型：选择"Web应用开发"

5. 点击"确定"，等待1-2分钟创建完成

6. **重要：记下环境ID**
   - 格式：`env-xxxxxx`
   - 在环境概览页面可以看到

---

## 🚀 部署方式选择

### 方式一：使用CloudBase工具部署（推荐）

#### 步骤1：获取环境ID

1. 在CloudBase控制台，点击刚创建的环境
2. 在"环境概览"页面找到"环境ID"
3. 复制环境ID（如：`env-xxxxxxxx`）

#### 步骤2：部署服务

**在AI编辑器中告诉我：**
```
我的CloudBase环境ID是：env-xxxxxxxx
请帮我部署项目
```

我会自动为您：
1. 部署到CloudBase CloudRun
2. 配置公网访问
3. 提供访问地址

---

### 方式二：使用控制台手动部署

#### 步骤1：进入CloudRun

1. 在CloudBase控制台，点击左侧菜单"云托管" → "CloudRun"
2. 点击"新建服务"

#### 步骤2：配置服务

1. **基本信息**：
   - 服务名称：`yishengyijuan`
   - 服务类型：选择"容器服务"
   - 部署方式：选择"代码库部署"

2. **代码配置**：
   - 选择"GitHub"或"Gitee"
   - 授权并选择你的仓库
   - 分支：`main`

3. **规格配置**：
   - CPU：0.25核（免费）
   - 内存：0.5GB（免费）
   - 最小实例：0（免费）
   - 最大实例：1

4. **高级配置**：
   - 端口：5000
   - 环境变量：
     - `FLASK_ENV` = `production`
     - `PORT` = `5000`

5. 点击"下一步" → "完成"

#### 步骤3：配置访问

1. 服务创建后，点击"访问配置"
2. 选择"公网访问"
3. 系统会自动分配域名：
   ```
   https://yishengyijuan-xxxx.gz.apigw.tencentcs.com
   ```

---

## 📦 方式三：使用Docker镜像部署

### 步骤1：构建Docker镜像

```bash
# 进入项目目录
cd "c:\Users\41065\Desktop\智慧教育\一生一卷系统"

# 构建镜像
docker build -t yishengyijuan:latest .
```

### 步骤2：推送到腾讯云镜像仓库

```bash
# 登录腾讯云镜像仓库
docker login --username=你的账号 ccr.ccs.tencentyun.com

# 标记镜像
docker tag yishengyijuan:latest ccr.ccs.tencentyun.com/namespace/yishengyijuan:latest

# 推送镜像
docker push ccr.ccs.tencentyun.com/namespace/yishengyijuan:latest
```

### 步骤3：在CloudRun中使用镜像

1. 创建服务时选择"镜像部署"
2. 选择刚才推送的镜像
3. 配置端口和资源规格
4. 完成部署

---

## 🎯 推荐方案（最简单）

**我推荐使用"方式一：CloudBase工具部署"**

只需告诉我环境ID，我会自动完成：
1. ✅ 构建项目
2. ✅ 部署服务
3. ✅ 配置域名
4. ✅ 提供访问地址

---

## ⚠️ 重要注意事项

### 1. 数据库配置
- CloudBase默认使用SQLite
- 如需持久化数据，建议：
  - 使用CloudBase提供的MySQL数据库
  - 或使用文档数据库

### 2. 文件存储
- 上传的文件建议存储到CloudBase云存储
- 配置方法见：`.codebuddy/rules/tcb/rules/cloud-storage-web/rule.md`

### 3. 资源限制
免费额度：
- 并发：1万次/月
- 数据库读：450万次/月
- 数据库写：225万次/月
- 存储：5GB

### 4. 冷启动
如果最小实例设为0，首次访问可能需要等待5-10秒唤醒。

---

## 💰 费用说明

### 按量计费模式
- **免费额度**：每月有免费额度，够个人使用
- **超出费用**：按实际使用量计费
- **预估成本**：个人使用通常在免费额度内

### 包年包月模式
- 固定费用，适合生产环境
- 建议先用按量计费测试

---

## 🔍 常见问题

### Q1: 部署后无法访问？
**解决方案：**
1. 检查服务状态是否为"运行中"
2. 检查访问配置是否开启"公网访问"
3. 查看服务日志排查错误

### Q2: 数据库连接失败？
**解决方案：**
1. 确保数据库实例已创建
2. 检查数据库连接配置
3. 确认安全组规则允许访问

### Q3: 静态文件404？
**解决方案：**
1. 确认静态文件路径正确
2. 检查Flask配置中的static_folder

### Q4: 服务一直重启？
**解决方案：**
1. 查看服务日志
2. 检查启动命令是否正确
3. 确认端口配置为5000

---

## 📞 获取帮助

- CloudBase文档：https://cloud.tencent.com/document/product/876
- 控制台：https://console.cloud.tencent.com/tcb
- 工单系统：https://console.cloud.tencent.com/workorder

---

## 🎉 完成！

部署成功后，你的公网访问地址为：
```
https://你的服务名-xxxx.gz.apigw.tencentcs.com
```

或者使用CloudBase提供的域名：
```
https://你的环境ID.tcb-api.tencentcloudapi.com
```

---

## 🔄 更新部署

当你修改代码后，重新部署：
1. 推送新代码到GitHub/Gitee
2. 在CloudRun控制台点击"重新部署"
3. 或使用AI编辑器工具自动部署

---

## 📝 下一步

1. ✅ 开通CloudBase服务
2. ✅ 获取环境ID
3. ✅ 告诉我环境ID，我帮您部署
4. ✅ 获得公网访问地址
5. ✅ 分享给其他人访问

现在就去腾讯云控制台创建环境吧！
