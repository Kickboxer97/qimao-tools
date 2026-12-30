---
name: qimao-tools
description: 七猫作家后台轻量命令行工具（qimao-tools）的使用手册。用于查询七猫作品/分卷、把本地 Markdown 章节新建为草稿（自动剥离 YAML 头和「第X章」前缀），以及把远端草稿箱或已发布章节同步回本地。适配 postmarketOS / Linux ARM64，纯 Python HTTP 无浏览器依赖。
---

# qimao-tools 使用手册

仓库位置：`/home/user/Projects/qimao-tools`（GitHub：`Kickboxer97/qimao-tools`）

## 运行前提
- Cookie 保存于 `~/.config/qimao-tools/cookies.json`（权限 `600`）。
- 关键 Cookie 字段：`author-token`、`qimao-token`、`puid`（从 `https://zuozhe.qimao.com` 的 F12 → Network → Request Headers 获取）。
- 若 Cookie 失效，运行：
  ```bash
  cd /home/user/Projects/qimao-tools
  PYTHONPATH=src python3 -m qimao_tools.cli cookie-set "整行Cookie"
  ```

## 常用命令

### 1. 查询作品与分卷
```bash
cd /home/user/Projects/qimao-tools
PYTHONPATH=src python3 -m qimao_tools.cli books
PYTHONPATH=src python3 -m qimao_tools.cli volumes --book-id <BOOK_ID>
```

### 2. 本地预览章节解析
解析时会自动剥离 YAML frontmatter（`--- ... ---`），并去掉标题里的 `第X章 ` 前缀（七猫后台会自动补上）：
```bash
cd /home/user/Projects/qimao-tools
PYTHONPATH=src python3 -m qimao_tools.cli preview "/path/to/第001章 标题.md"
```

### 3. 新建草稿章节（上传）
底层自动完成两步签名请求：`POST /api/pc/v2/book-chapter/upload-chapter` 拿 `chapter_id`，再 `POST /api/pc/v2/book-chapter/save-chapter` 同时写入 `chapter_name`、`chapter_name_v2` 与 `<p>...</p>` HTML 正文：
```bash
cd /home/user/Projects/qimao-tools
PYTHONPATH=src python3 -m qimao_tools.cli create-chapter "/path/to/第001章 标题.md" --book-id <BOOK_ID> --volume-id <VOLUME_ID>
```
- 不传 `--volume-id` 时默认传 `"0"`。
- 只保存草稿，不加多余验证。

### 4. 把远端章节同步回本地（拉取）
底层调用带签名的 `GET /api/pc/v1/book-chapter/list` 和 `GET /api/pc/v1/book-chapter/chapter-index`，把 HTML 正文还原为纯文本段落，保存为 `第XXX章 标题.md`：
```bash
cd /home/user/Projects/qimao-tools
# 拉取草稿箱
PYTHONPATH=src python3 -m qimao_tools.cli pull --book-id <BOOK_ID> --out-dir "/path/to/输出目录"
# 拉取已发布章节
PYTHONPATH=src python3 -m qimao_tools.cli pull --book-id <BOOK_ID> --out-dir "/path/to/输出目录" --published
```

## 注意事项
- 工具内部已设置 `session.trust_env = False`，绕过系统代理直连七猫后台。
- **严禁**把真实 Cookie、`cookies.json` 或抓包脚本提交到 git。
- 批量上传前请先过滤掉 `.sync-conflict-` 或测试文件。
