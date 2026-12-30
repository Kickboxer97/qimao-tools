import tempfile
import unittest
from pathlib import Path

from qimao_tools.chapter import parse_chapter_file


class TestChapterParser(unittest.TestCase):
    def test_parse_markdown_heading_and_word_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "第001章_启程.md"
            p.write_text("# 第001章 启程\n\n天还没亮，风很大。\n他背上行囊。", encoding="utf-8")
            chap = parse_chapter_file(p)
            self.assertEqual(chap.chapter_no, 1)
            self.assertEqual(chap.title, "第001章 启程")
            self.assertEqual(chap.word_count, len("天还没亮，风很大。他背上行囊。"))


if __name__ == "__main__":
    unittest.main()
