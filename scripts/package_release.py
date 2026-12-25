"""Validate the tracked publishing templates and build a distribution ZIP."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "README.md",
    "LICENSE",
    "CHANGELOG.md",
    "design-tokens.json",
    "alethic.cls",
    "alethic.dotx",
    "alethic.mplstyle",
    "alethic_plot.py",
    "examples/report.tex",
    "examples/plot.py",
    "scripts/package_release.py",
    "scripts/render_release.py",
    "tests/test_release.py",
)


def release_name(files):
    for name in FILES:
        if not files[name].strip():
            raise ValueError(f"Empty release input: {name}")

    token_text = files["design-tokens.json"].decode("utf-8")
    tokens = json.loads(token_text)
    references = re.findall(r'"\{([A-Za-z][\w.]*)\}"', token_text)
    for path in references:
        value = tokens
        for key in path.split("."):
            value = value[key]

    meta = tokens["meta"]
    version = meta["version"]
    edition = meta["base"].removeprefix("Print ")
    if not re.fullmatch(r"[A-Z]\.\d+", edition) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Expected a print edition such as D.3 and a version such as 0.2.3")
    if f"v{version} Alethic Insight {meta['base']}" not in files["alethic.cls"].decode("utf-8"):
        raise ValueError("The LaTeX class and design tokens specify different versions")
    if f"## {version}" not in files["CHANGELOG.md"].decode("utf-8"):
        raise ValueError("The release is missing from CHANGELOG.md")

    return f"Alethic-Publishing-{edition.replace('.', '')}-{version}.zip"


def check_word(data):
    with ZipFile(BytesIO(data)) as template:
        corrupt = template.testzip()
        if corrupt:
            raise ValueError(f"Invalid Word template member {corrupt}")

        types = ElementTree.fromstring(template.read("[Content_Types].xml"))
        content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml"
        if not any(
            part.get("PartName") == "/word/document.xml" and part.get("ContentType") == content_type
            for part in types
        ):
            raise ValueError("Expected a macro-free Word template")

        w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        document = ElementTree.fromstring(template.read("word/document.xml"))
        styles = ElementTree.fromstring(template.read("word/styles.xml"))
        sections = list(document.iter(w + "sectPr"))
        columns = [section.find(w + "cols") for section in sections]
        if [col.get(w + "num", "1") if col is not None else "1" for col in columns] != ["1", "2"]:
            raise ValueError("Expected a full-width section followed by two columns")
        if not {"Caption", "AIFigureLabel"} <= {s.get(w + "styleId") for s in styles}:
            raise ValueError("Missing caption styles")
        captions = document.findall(f".//{w}p/{w}pPr/{w}pStyle[@{w}val='Caption']/../..")
        if not any(
            p.find(f".//{w}rStyle[@{w}val='AIFigureLabel']") is not None
            and any("SEQ Figure" in (field.text or "") for field in p.iter(w + "instrText"))
            and any("两种模型的训练过程" in (t.text or "") for t in p.iter(w + "t"))
            for p in captions
        ):
            raise ValueError("Missing numbered figure caption in the sample")

        core = ElementTree.fromstring(template.read("docProps/core.xml"))
        for part in core:
            if part.tag.rsplit("}", 1)[-1] in {"creator", "lastModifiedBy"} and (part.text or "").strip():
                raise ValueError("Remove personal author metadata from the Word template")


def check_archive(archive, files):
    if archive.namelist() != list(files) or any(
        archive.read(name) != data for name, data in files.items()
    ):
        raise ValueError("The archive contents do not match the verified inputs")


def write_release(target, files):
    bundle = BytesIO()
    with ZipFile(bundle, "w") as archive:
        for name, data in files.items():
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)

    with ZipFile(bundle) as archive:
        check_archive(archive, files)

    target.parent.mkdir(exist_ok=True)
    with target.open("xb") as output:
        output.write(bundle.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--render", type=Path, metavar="ZIP", help="render an exact copy of this release")
    mode.add_argument("--check", action="store_true", help="validate the inputs without writing a ZIP")
    args = parser.parse_args()

    files = {name: (ROOT / name).read_bytes() for name in FILES}
    name = release_name(files)
    check_word(files["alethic.dotx"])
    if args.check:
        print(f"Validated {len(files)} inputs for {name}")
        return

    if args.render:
        from render_release import render

        data = args.render.read_bytes()
        with ZipFile(BytesIO(data)) as archive:
            check_archive(archive, files)
            render(archive, ROOT / "dist")
        print(f"Verified {name} SHA256 {sha256(data).hexdigest()}")
        return

    target = ROOT / "dist" / name
    write_release(target, files)
    print(f"Built and validated {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
