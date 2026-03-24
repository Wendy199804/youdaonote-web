# Youdao Note Skill for ClawHub

为 OpenClaw / ClawHub 开发的有道云笔记 Skill，支持读写笔记和网页剪藏。

## 认证方式

使用**浏览器 Cookie** 认证，不需要申请官方 Consumer Key，不依赖 OpenAPI。

### 获取 Cookie
1. 在浏览器打开 [有道云笔记网页版](https://note.youdao.com/)，登录你的账号。
2. 按 `F12` 打开开发者工具，切换到 **Network** 面板。
3. 刷新页面，点击任意一个 XHR 请求（如 `check-alive`）。
4. 在右侧 **Request Headers** 中找到 `Cookie`，复制其完整值。

### 设置环境变量

**Windows (PowerShell)**：
```powershell
[System.Environment]::SetEnvironmentVariable(
    "YOUDAO_COOKIE",
    "__yadk_uid=SoONRlvdGghilaHK3uiMYr7KKL7Rx781; OUTFOX_SEARCH_USER_ID_NCOO=486792887.54891056; ...",
    "User"
)
```

**macOS / Linux**：
```bash
export YOUDAO_COOKIE="__yadk_uid=SoONRlvdGghilaHK3uiMYr7KKL7Rx781; OUTFOX_SEARCH_USER_ID_NCOO=486792887.54891056; ..."
```

> ⚠️ 添加到**用户变量**即可，不需要管理员权限。添加完成后**重启终端或 IDE** 让变量生效。

### 安装依赖
```bash
pip install requests
```

## 使用命令

```bash
# 搜索笔记（推荐，可用于查找文件ID和目录ID）
py youdao_api.py search "关键词"

# 列出指定目录文件
py youdao_api.py list --dir "WEBe72b0f1a..."

# 读取单篇笔记
py youdao_api.py read "笔记FileID"

# 批量读取目录下的所有笔记
py youdao_api.py read_all "目录ID"

# 在指定目录创建笔记
py youdao_api.py create "标题" "内容" --dir "目录ID"

# 网页剪藏
py youdao_api.py clip "https://example.com/article"
```

## 发布到 ClawHub
```bash
npx clawhub@latest publish
```

用户安装：
```bash
npx clawhub@latest install youdaonote
```

## 安全说明
- Cookie 仅通过环境变量注入脚本，绝不硬编码。
- 脚本不记录、不打印任何凭证信息。
- 仅使用标准 `requests` 库，无额外危险依赖。
