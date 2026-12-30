import tempfile
import unittest
from pathlib import Path

from qimao_tools.chapter import parse_chapter_file
from qimao_tools.client import html_to_text


class TestChapterParser(unittest.TestCase):
    def test_parse_markdown_heading_and_word_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "第001章_启程.md"
            p.write_text("# 第001章 启程\n\n天还没亮，风很大。\n他背上行囊。", encoding="utf-8")
            chap = parse_chapter_file(p)
            self.assertEqual(chap.chapter_no, 1)
            self.assertEqual(chap.title, "启程")
            self.assertEqual(chap.word_count, len("天还没亮，风很大。他背上行囊。"))

    def test_strip_yaml_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "第002章 满桶红膏青蟹.md"
            p.write_text(
                '---\n章节ID: "123"\n已发布: true\nstatus: 已完稿\n---\n\n正文第一段。\n',
                encoding="utf-8",
            )
            chap = parse_chapter_file(p)
            self.assertEqual(chap.chapter_no, 2)
            self.assertEqual(chap.title, "满桶红膏青蟹")
            self.assertEqual(chap.content, "正文第一段。")

    def test_html_to_text(self):
        self.assertEqual(
            html_to_text("<p>第一段。</p><p>第二段&amp;结束。</p>"),
            "第一段。\n\n第二段&结束。",
        )


if __name__ == "__main__":
    unittest.main()
