"""七猫作家后台纯 HTTP 客户端骨架（无浏览器依赖）。"""

from pathlib import Path
import hashlib
import json
import os
import time
import requests


DEFAULT_COOKIE_PATH = Path(
    os.environ.get("QIMAO_COOKIE_FILE", "~/.config/qimao-tools/cookies.json")
).expanduser()

BASE_URL = "https://zuozhe.qimao.com"
SIGN_SECRET = "e4dgHJb831kSWNw4"
DEFAULT_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def _md5(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def _text_to_html(content: str) -> str:
    """将纯文本按行包装为七猫编辑器所需的 <p>...</p> HTML。"""
    lines = [line.strip() for line in content.replace("\r\n", "\n").split("\n")]
    paras = [f"<p>{line}</p>" for line in lines if line]
    return "".join(paras) if paras else "<p></p>"


def build_signed_json(payload: dict) -> tuple[str, str, str]:
    """按七猫前端 axios 拦截器规则生成紧凑 JSON body、b-sign、sign。"""
    obj = {k: v for k, v in payload.items() if v is not None and v != ""}
    obj["t"] = int(time.time() * 1000)
    body = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    b_sign = _md5(body + SIGN_SECRET)
    sign = _md5("AUTHORIZATION=" + SIGN_SECRET)
    return body, b_sign, sign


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

    def _post_json_signed(self, path: str, payload: dict) -> dict:
        body, b_sign, sign = build_signed_json(payload)
        resp = self.session.post(
            f"{BASE_URL}{path}",
            data=body.encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "sign": sign,
                "b-sign": b_sign,
                "pc-version": "2.1.7",
                "screen": "1080,2310",
            },
            timeout=15,
        )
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

    def list_drafts(self, book_id: str, page: int = 1, page_size: int = 200) -> list[dict]:
        res = self._get(
            "/api/pc/v1/book-chapter/list",
            params={"book_id": str(book_id), "chapter_status": "3", "page": page, "page_size": page_size},
        )
        data = res.get("data", {})
        if isinstance(data, list):
            return data
        return data.get("list", data.get("chapter_list", []))

    def update_draft(
        self,
        book_id: str,
        chapter_id: str,
        chapter_index: str,
        title: str,
        content: str,
        volume_id: str = "",
    ) -> dict:
        vol = str(volume_id) if volume_id else "0"
        return self._post_json_signed(
            "/api/pc/v2/book-chapter/save-chapter",
            {
                "book_id": str(book_id),
                "chapter_id": str(chapter_id),
                "chapter_type": "1",
                "chapter_index": str(chapter_index),
                "chapter_name": title,
                "chapter_name_v2": title,
                "is_vip": "0",
                "chapter_content": _text_to_html(content),
                "publish_type": "3",
                "volume_id": vol,
                "volume_content_type": "0",
                "disclaimer_type": "1",
                "pc_version": "1.0.0",
                "aigc_list": [],
                "aigc_apply_times": "0",
            },
        )

    def save_draft(self, book_id: str, title: str, content: str, volume_id: str = "") -> dict:
        vol = str(volume_id) if volume_id else "0"
        created = self._post_json_signed(
            "/api/pc/v2/book-chapter/upload-chapter",
            {
                "book_id": str(book_id),
                "chapter_type": "1",
                "publish_type": "3",
                "volume_id": vol,
            },
        )
        data = created.get("data", {})
        chapter_id = str(data.get("chapter_id", ""))
        chapter_index = str(data.get("chapter_index", "1"))
        if not chapter_id:
            return created
        return self.update_draft(book_id, chapter_id, chapter_index, title, content, volume_id)
