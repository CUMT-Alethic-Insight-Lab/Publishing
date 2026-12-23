"""Validate the tracked publishing templates and build a distribution ZIP."""

import argparse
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
)


def release_name(files):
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

        for name in ("word/document.xml", "word/styles.xml"):
            ElementTree.fromstring(template.read(name))

        core = ElementTree.fromstring(template.read("docProps/core.xml"))
        for part in core:
            if part.tag.rsplit("}", 1)[-1] in {"creator", "lastModifiedBy"} and (part.text or "").strip():
                raise ValueError("Remove personal author metadata from the Word template")


def write_release(target, files):
    bundle = BytesIO()
    with ZipFile(bundle, "w") as archive:
        for name, data in files.items():
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)

    with ZipFile(bundle) as archive:
        if archive.namelist() != list(files) or any(
            archive.read(name) != data for name, data in files.items()
        ):
            raise ValueError("The archive contents do not match the verified inputs")

    target.parent.mkdir(exist_ok=True)
    target.write_bytes(bundle.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate the inputs without writing a ZIP")
    args = parser.parse_args()

    files = {name: (ROOT / name).read_bytes() for name in FILES}
    name = release_name(files)
    check_word(files["alethic.dotx"])
    if args.check:
        print(f"Validated {len(files)} inputs for {name}")
        return

    target = ROOT / "dist" / name
    write_release(target, files)
    print(f"Built and validated {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
