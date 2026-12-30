"""七猫作家后台纯 HTTP 客户端骨架（无浏览器依赖）。"""

from pathlib import Path
import json
import os
import requests


DEFAULT_COOKIE_PATH = Path(
    os.environ.get("QIMAO_COOKIE_FILE", "~/.config/qimao-tools/cookies.json")
).expanduser()

BASE_URL = "https://zuozhe.qimao.com"
DEFAULT_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def parse_cookie_string(cookie_str: str) -> dict[str, str]:
    cookies: dict[str, str] = {}
    for item in cookie_str.split(";"):
        item = item.strip()
        if not item or "=" not in item:
            continue
        k, v = item.split("=", 1)
        cookies[k.strip()] = v.strip()
    return cookies


def save_cookies(cookie_str: str, path: Path = DEFAULT_COOKIE_PATH) -> Path:
    data = parse_cookie_string(cookie_str)
    if not data:
        raise ValueError("Cookie 字符串为空或格式不正确")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.chmod(path, 0o600)
    return path


def load_cookies(path: Path = DEFAULT_COOKIE_PATH) -> dict[str, str]:
    if not path.exists():
        raise FileNotFoundError(f"未找到 Cookie 文件：{path}，请先运行 cookie-set")
    return json.loads(path.read_text(encoding="utf-8"))


class QimaoClient:
    """纯 requests 客户端。后续抓包补齐真实接口后即可直接发布。"""

    def __init__(self, cookies: dict[str, str] | None = None, cookie_path: Path = DEFAULT_COOKIE_PATH):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": DEFAULT_UA,
                "Referer": f"{BASE_URL}/",
                "Origin": BASE_URL,
            }
        )
        loaded = cookies if cookies is not None else load_cookies(cookie_path)
        self.session.cookies.update(loaded)

    def list_books(self) -> list[dict]:
        raise NotImplementedError("待抓包对接七猫作家后台作品列表接口")

    def save_draft(self, book_id: str, title: str, content: str, volume_id: str = "") -> dict:
        raise NotImplementedError("待抓包对接七猫作家后台保存草稿接口")

    def publish_chapter(self, book_id: str, title: str, content: str, volume_id: str = "") -> dict:
        raise NotImplementedError("待抓包对接七猫作家后台发布章节接口")
