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
        self.session.trust_env = False
        self.session.headers.update(
            {
                "User-Agent": DEFAULT_UA,
                "Referer": f"{BASE_URL}/",
                "Origin": BASE_URL,
            }
        )
        loaded = cookies if cookies is not None else load_cookies(cookie_path)
        self.session.cookies.update(loaded)

    def _get(self, path: str, params: dict | None = None) -> dict:
        resp = self.session.get(f"{BASE_URL}{path}", params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, data: dict | None = None, as_json: bool = False) -> dict:
        kwargs = {"json": data} if as_json else {"data": data}
        resp = self.session.post(f"{BASE_URL}{path}", timeout=15, **kwargs)
        resp.raise_for_status()
        return resp.json()

    def list_books(self) -> list[dict]:
        res = self._get("/api/pc/v1/book/book-list-v2")
        return res.get("data", {}).get("list", [])

    def list_volumes(self, book_id: str) -> list[dict]:
        res = self._get("/api/pc/v1/book-chapter/volume-list", params={"book_id": book_id})
        data = res.get("data", {})
        if isinstance(data, list):
            return data
        return data.get("list", data.get("volume_list", []))

    def save_draft(self, book_id: str, title: str, content: str, volume_id: str = "") -> dict:
        payload = {
            "book_id": str(book_id),
            "title": title,
            "content": content,
            "volume_id": str(volume_id),
            "is_draft": "1",
        }
        return self._post("/api/pc/v1/book-chapter/save-chapter", data=payload)

    def publish_chapter(self, book_id: str, title: str, content: str, volume_id: str = "") -> dict:
        draft = self.save_draft(book_id, title, content, volume_id)
        chapter_id = (
            draft.get("data", {}).get("id")
            or draft.get("data", {}).get("chapter_id")
        )
        if not chapter_id:
            return draft
        return self._post(
            "/api/pc/v1/book-chapter/draft-publish",
            data={"book_id": str(book_id), "chapter_id": str(chapter_id)},
        )
