# qimao-tools

适配 **postmarketOS / Linux ARM64（红米 5 Plus）** 的轻量级七猫作家后台命令行工具。

## 特点
- **零浏览器依赖**：不装 Node.js / Playwright / Chromium，只用 Python + `requests` 直连 HTTP 接口（自带 `trust_env = False` 绕过代理）。
- **完整签名复现**：内置七猫作家后台的 `sign` / `b-sign` MD5 签名逻辑（POST JSON 与 GET 列表）。
- **双向同步**：支持新建草稿章节（自动剥离 YAML frontmatter、自动去掉 `第X章` 前缀），也支持把远端草稿或已发布章节同步回本地。

## Cookie 从哪里获取、关键字段名是什么

1. 在电脑浏览器登录 `https://zuozhe.qimao.com`。
2. 按 **F12** 打开开发者工具 → 切到 **Network（网络）** → 刷新页面 → 随便点一条 `zuozhe.qimao.com` 的请求。
3. 在 **Request Headers（请求头）** 里复制整行 `Cookie:` 的值，保存到本机：
   ```bash
   PYTHONPATH=src python3 -m qimao_tools.cli cookie-set "粘贴整行Cookie"
   ```
   文件会保存在 `~/.config/qimao-tools/cookies.json`（权限 `600`，不会提交到 git）。

### 关键 Cookie 字段名（至少需要这 3 个）
| 字段名 | 说明 |
| --- | --- |
| `author-token` | 七猫作家后台登录态凭证（核心） |
| `qimao-token` | 七猫主站 JWT 登录凭证（核心） |
| `puid` | 作家账号 UID（核心） |

> 其他字段（如 `uuid`、`acw_tc`、`HMACCOUNT` 等）直接随整行 Cookie 一起保存即可，**不要**把真实 Cookie 提交到 git 或发到公开场合。

## 常用命令

> **提示**：下面命令里的 `<BOOK_ID>`、`<VOLUME_ID>`、`/path/to/...` 都是占位符，请先运行 `books` 和 `volumes` 查出你自己的实际值再替换进去。

```bash
# 1. 查看当前账号下的作品，拿到你的 <BOOK_ID>
PYTHONPATH=src python3 -m qimao_tools.cli books

# 2. 查看指定作品的分卷，拿到你的 <VOLUME_ID>
PYTHONPATH=src python3 -m qimao_tools.cli volumes --book-id <BOOK_ID>

# 3. 本地预览章节解析（会自动剥离 YAML 头和「第X章」前缀）
PYTHONPATH=src python3 -m qimao_tools.cli preview /path/to/第001章_标题.md

# 4. 根据书籍新建章节（保存草稿，无需浏览器、无多余验证；不传 --volume-id 默认传 0）
PYTHONPATH=src python3 -m qimao_tools.cli create-chapter /path/to/第001章_标题.md --book-id <BOOK_ID> --volume-id <VOLUME_ID>

# 5. 把远端草稿箱同步回本地目录
PYTHONPATH=src python3 -m qimao_tools.cli pull --book-id <BOOK_ID> --out-dir /path/to/输出目录

# 6. 把远端已发布章节同步回本地目录
PYTHONPATH=src python3 -m qimao_tools.cli pull --book-id <BOOK_ID> --out-dir /path/to/输出目录 --published

# 运行单元测试
PYTHONPATH=src python3 -m unittest discover -s tests
```
