"""qimao-tools 命令行入口。"""

import argparse
import sys

from .chapter import parse_chapter_file
from .client import DEFAULT_COOKIE_PATH, QimaoClient, save_cookies


def _cmd_preview(args: argparse.Namespace) -> int:
    chap = parse_chapter_file(args.file)
    print(f"文件：{chap.path}")
    print(f"章号：{chap.chapter_no if chap.chapter_no is not None else '未识别'}")
    print(f"标题：{chap.title}")
    print(f"字数（去空白）：{chap.word_count}")
    head = chap.content[:120].replace("\n", " / ")
    print(f"开头预览：{head}")
    return 0


def _cmd_cookie_set(args: argparse.Namespace) -> int:
    saved = save_cookies(args.cookie)
    print(f"已保存 Cookie 到：{saved}")
    return 0


def _cmd_books(args: argparse.Namespace) -> int:
    client = QimaoClient()
    books = client.list_books()
    if not books:
        print("当前账号下没有作品。")
        return 0
    for b in books:
        print(f"{b.get('book_id')}\t{b.get('title')}\t字数:{b.get('total_words', 0)}")
    return 0


def _cmd_volumes(args: argparse.Namespace) -> int:
    client = QimaoClient()
    vols = client.list_volumes(args.book_id)
    for v in vols:
        print(f"{v.get('id') or v.get('volume_id')}\t{v.get('name') or v.get('volume_name') or v.get('title')}")
    return 0


def _cmd_create_chapter(args: argparse.Namespace) -> int:
    chap = parse_chapter_file(args.file)
    client = QimaoClient()
    res = client.save_draft(args.book_id, chap.title, chap.content, args.volume_id)
    print(res)
    return 0


def _cmd_pull(args: argparse.Namespace) -> int:
    client = QimaoClient()
    is_draft = 0 if args.published else 1
    saved = client.pull_chapters(args.book_id, args.out_dir, is_draft=is_draft)
    print(f"已同步 {len(saved)} 章到：{args.out_dir}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="qimao-tools", description="七猫作家后台轻量命令行工具")
    sub = parser.add_subparsers(dest="command", required=True)

    p_prev = sub.add_parser("preview", help="本地解析并预览 Markdown/TXT 章节")
    p_prev.add_argument("file", help="章节文件路径")
    p_prev.set_defaults(func=_cmd_preview)

    p_cookie = sub.add_parser("cookie-set", help=f"保存浏览器 Cookie 到 {DEFAULT_COOKIE_PATH}")
    p_cookie.add_argument("cookie", help="Cookie 请求头字符串")
    p_cookie.set_defaults(func=_cmd_cookie_set)

    p_books = sub.add_parser("books", help="列出当前账号下的作品")
    p_books.set_defaults(func=_cmd_books)

    p_vols = sub.add_parser("volumes", help="列出指定作品的分卷")
    p_vols.add_argument("--book-id", required=True, help="七猫作品 ID")
    p_vols.set_defaults(func=_cmd_volumes)

    p_create = sub.add_parser("create-chapter", help="根据书籍新建章节（保存草稿）")
    p_create.add_argument("file", help="章节文件路径")
    p_create.add_argument("--book-id", required=True, help="七猫作品 ID")
    p_create.add_argument("--volume-id", default="", help="分卷 ID（可选）")
    p_create.set_defaults(func=_cmd_create_chapter)

    p_pull = sub.add_parser("pull", help="把远端章节正文同步回本地目录")
    p_pull.add_argument("--book-id", required=True, help="七猫作品 ID")
    p_pull.add_argument("--out-dir", required=True, help="本地输出目录")
    p_pull.add_argument("--published", action="store_true", help="同步已发布章节（默认同步草稿箱）")
    p_pull.set_defaults(func=_cmd_pull)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
