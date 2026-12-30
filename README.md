# qimao-tools

适配 **postmarketOS / Linux ARM64（红米 5 Plus）** 的轻量级七猫作家后台命令行工具。

## 设计目标
- **零浏览器依赖**：不装 Node.js / Playwright / Chromium，只用 Python + `requests` 直接走 HTTP 接口。
- **低内存占用**：在红米 5 Plus 上秒启动、低开销。
- **对齐本地写作习惯**：直接解析 Markdown 章节文件（如 `第001章_标题.md`），先本地预览核对，再调用接口上传。

## 当前进度
- [x] 仓库骨架与本地章节解析（`parse` / `preview`）
- [x] Cookie 本地存储（`cookie-set`）
- [x] HTTP 客户端骨架（`QimaoClient`）
- [ ] 对接七猫作家后台（`zuozhe.qimao.com`）真实接口：
  - 获取作品列表 / 分卷列表
  - 保存草稿
  - 发布章节（含二次确认）

## 快速使用（当前已可用部分）

```bash
# 查看章节解析预览
PYTHONPATH=src python3 -m qimao_tools.cli preview /path/to/第001章_标题.md

# 保存从浏览器复制的 Cookie（保存到 ~/.config/qimao-tools/cookies.json）
PYTHONPATH=src python3 -m qimao_tools.cli cookie-set "你的Cookie字符串"

# 运行单元测试
PYTHONPATH=src python3 -m unittest discover -s tests
```

## 下一步对接接口需要准备什么
在电脑浏览器登录 `https://zuozhe.qimao.com` 打开开发者工具（F12 → Network），抓取以下请求信息（**不要提交到 git**）：
1. 获取作品列表的接口 URL / 方法 / 请求头
2. 创建/保存草稿章节的接口 URL / 方法 / 表单或 JSON 字段
3. 发布章节的接口 URL / 方法 / 关键参数
