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


def _cmd_publish(args: argparse.Namespace) -> int:
    chap = parse_chapter_file(args.file)
    client = QimaoClient()
    if args.draft:
        res = client.save_draft(args.book_id, chap.title, chap.content, args.volume_id)
        print(res)
    else:
        if not args.confirm_publish:
            print("安全拦截：正式发布必须加上 --confirm-publish（或改用 --draft 保存草稿）", file=sys.stderr)
            return 2
        res = client.publish_chapter(args.book_id, chap.title, chap.content, args.volume_id)
        print(res)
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

    p_pub = sub.add_parser("publish", help="上传章节到七猫作家后台")
    p_pub.add_argument("file", help="章节文件路径")
    p_pub.add_argument("--book-id", required=True, help="七猫作品 ID")
    p_pub.add_argument("--volume-id", default="", help="分卷 ID（可选）")
    p_pub.add_argument("--draft", action="store_true", help="仅保存草稿")
    p_pub.add_argument("--confirm-publish", action="store_true", help="确认正式发布")
    p_pub.set_defaults(func=_cmd_publish)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
