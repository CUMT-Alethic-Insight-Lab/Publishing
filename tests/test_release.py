"""Regression checks using in-memory mutations of the shipped samples."""

from io import BytesIO
import unittest
from zipfile import ZipFile

from scripts import package_release as release
from scripts.render_release import check_svg


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {name: (release.ROOT / name).read_bytes() for name in release.FILES}

    def test_reference(self):
        release.release_name(self.files)
        release.check_word(self.files["alethic.dotx"])

    def test_blank_inputs(self):
        for name in ("alethic.mplstyle", "examples/report.tex", "examples/plot.py"):
            for content in (b"", b"\n  \t"):
                with self.subTest(name=name, content=content), self.assertRaisesRegex(ValueError, name):
                    release.release_name({**self.files, name: content})

    def test_word_structure(self):
        for source, replacement, message in (
            (b'w:num="2"', b'w:num="1"', "columns"),
            (b"SEQ Figure", b"SEQ Table", "caption"),
            (b"AIFigureLabel", b"OtherLabel", "caption"),
        ):
            with self.subTest(source=source):
                output = BytesIO()
                with ZipFile(BytesIO(self.files["alethic.dotx"])) as template, ZipFile(output, "w") as mutated:
                    for name in template.namelist():
                        data = template.read(name)
                        if name == "word/document.xml":
                            data = data.replace(source, replacement)
                        mutated.writestr(name, data)
                with self.assertRaisesRegex(ValueError, message):
                    release.check_word(output.getvalue())

    def test_reject_changed_zip(self):
        output = BytesIO()
        with ZipFile(output, "w") as archive:
            for name, data in self.files.items():
                archive.writestr(name, b"pass" if name == "examples/plot.py" else data)
        with ZipFile(output) as archive, self.assertRaisesRegex(ValueError, "archive contents"):
            release.check_archive(archive, self.files)

    def test_reject_outlined_svg(self):
        with self.assertRaisesRegex(ValueError, "editable"):
            check_svg(BytesIO(b'<svg xmlns="http://www.w3.org/2000/svg"><path/></svg>'))
