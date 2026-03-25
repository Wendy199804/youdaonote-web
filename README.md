# Youdao Note Skill

这个 Skill 用于在 Claw / OpenClaw 中操作有道云笔记，主要能力包括：
- 读取笔记内容（含新版压缩笔记）
- 搜索与遍历目录笔记
- 创建笔记

## 使用前提

### 1) 配置环境变量 `YOUDAO_COOKIE`
直接在系统环境变量中新增：
- 变量名：`YOUDAO_COOKIE`
- 变量值：浏览器里复制的**完整 Cookie 字符串**

这段完整 Cookie 必须包含：`YNOTE_CSTK`、`YNOTE_LOGIN`、`YNOTE_SESS`。

获取方式（简版）：
1. 登录 [有道云笔记网页版](https://note.youdao.com/)
2. F12 → Network → 任意请求
3. 复制 Request Headers 中的整段 `Cookie`

设置完成后重启终端/IDE，使环境变量生效。

### 2) 安装依赖
Skill 运行环境需要安装以下依赖：
- `requests`
- `brotli`（必须，用于解码 `Content-Encoding: br`）

安装命令：
```bash
pip install -r requirements.txt
```

## 说明
- 如果能列目录但读不到正文，优先检查 `YOUDAO_COOKIE` 是否过期，重新复制最新完整 Cookie。
- 搜索能力已按网页版请求协议调整，适合作为定位目录与笔记的入口。
- [`https://note.youdao.com/web/#/file/WExxx`](README.md) 这类目录链接**不是必须提供**；用户只给目录名、笔记标题、关键词，也可以先通过搜索和列目录来定位。
- 但如果用户能直接提供网页链接或明确目录 ID，定位会更快、更准。

## 面向用户的提问/使用示例

### 1. 创建笔记
- 例：在 https://note.youdao.com/web/#/file/WExxx 目录下创建笔记，标题「会议记录」
- 例：在「工作日志」文件夹里新建一篇笔记，标题是「周会纪要」

### 2. 读取单篇笔记
- 例：帮我看看「项目方案.note」这篇笔记写了什么
- 例：读取 ID 为 WEBxxx 的笔记内容

### 3. 搜索笔记
- 例：搜索「周报」相关的笔记
- 例：帮我找找有没有关于「OKR」的笔记

### 4. 列出目录里的笔记
- 例：列出「2026」文件夹里有哪些笔记
- 例：看看根目录都有什么
- 例：列出 https://note.youdao.com/web/#/file/WExxx 里的所有笔记

### 5. 批量读取并总结
- 例：把「工作日志」文件夹里的笔记都看一遍，整理成周报
- 例：把这个目录 https://note.youdao.com/web/#/file/WExxx 下的所有笔记读一遍，然后帮我总结重点
