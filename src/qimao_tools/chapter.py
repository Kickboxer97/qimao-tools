"""本地 Markdown/TXT 章节解析与字数统计。"""

from dataclasses import dataclass
from pathlib import Path
import re


_CHAPTER_NUM_RE = re.compile(r"第\s*(\d+)\s*章")
_CHAPTER_PREFIX_RE = re.compile(r"^第\s*\d+\s*章[\s_：:\-—]*")
_HEADING_RE = re.compile(r"^#+\s*(.+?)\s*$")
_FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\s*\n?", re.DOTALL)


@dataclass
class Chapter:
    path: Path
    chapter_no: int | None
    title: str
    content: str
    word_count: int


def parse_chapter_file(path: str | Path) -> Chapter:
    """读取本地 Markdown 或 TXT 章节文件，剥离 YAML frontmatter 并提取标题与正文。"""
    file_path = Path(path)
    raw = file_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    raw = _FRONTMATTER_RE.sub("", raw, count=1).strip()
    lines = raw.split("\n")

    title = ""
    body_lines: list[str] = []

    if lines:
        first = lines[0].strip()
        m = _HEADING_RE.match(first)
        if m:
            title = m.group(1).strip()
            body_lines = lines[1:]
        else:
            title = file_path.stem.replace("_", " ").strip()
            body_lines = lines

    content = "\n".join(body_lines).strip()

    chapter_no: int | None = None
    for text in (title, file_path.stem):
        num_match = _CHAPTER_NUM_RE.search(text)
        if num_match:
            chapter_no = int(num_match.group(1))
            break

    # 七猫后台会自动补上「第X章」，这里去掉前缀只保留纯标题
    clean_title = _CHAPTER_PREFIX_RE.sub("", title).strip() or title

    word_count = len(re.sub(r"\s+", "", content))
    return Chapter(
        path=file_path,
        chapter_no=chapter_no,
        title=clean_title,
        content=content,
        word_count=word_count,
    )
