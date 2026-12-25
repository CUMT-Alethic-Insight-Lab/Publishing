"""Render verified ZIP members in a fresh directory, retaining evidence."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import mkdtemp
from xml.etree import ElementTree


def check_pdf(path, *phrases):
    import pymupdf

    with pymupdf.open(path) as document:
        text = "".join(page.get_text() for page in document)
        compact = "".join(text.split())
        if not document.is_pdf or any("".join(p.split()) not in compact for p in phrases):
            raise ValueError(f"Missing expected sample text in {path.name}")
        fonts = {re.sub(r"^[A-Z]{6}\+", "", f[3]) for page in document for f in page.get_fonts()}
        print(f"{path.name}: {len(document)} pages, fonts {', '.join(sorted(fonts))}")


def check_svg(path):
    svg = "{http://www.w3.org/2000/svg}"
    root = ElementTree.parse(path).getroot()
    labels = {"".join(node.itertext()).strip() for node in root.iter(svg + "text")}
    if root.tag != svg + "svg" or not {"Epoch", "Training loss", "Adam", "SGD"} <= labels:
        raise ValueError("Expected editable axis and series labels in SVG")


def render(archive, dist):
    import matplotlib

    dist.mkdir(exist_ok=True)
    work = Path(mkdtemp(prefix="preflight-", dir=dist)).resolve()
    print(f"Render evidence: {work}", flush=True)
    root = work / "release"
    archive.extractall(root)
    env = dict(os.environ, MPLBACKEND="Agg", MPLCONFIGDIR=str(work / "mpl"))
    env.pop("PYTHONPATH", None)

    def run(*args):
        subprocess.run(args, cwd=root, env=env, check=True, timeout=300)

    office = shutil.which("soffice") or shutil.which("libreoffice")
    if not office:
        raise RuntimeError("Add LibreOffice soffice to PATH")
    profile = "-env:UserInstallation=" + (work / "profile").as_uri()
    run(office, profile, "--headless", "--version")
    run(office, profile, "--headless", "--convert-to", "pdf", "alethic.dotx")
    check_pdf(root / "alethic.pdf", "从训练轮次看分类模型的表现", "图1两种模型的训练过程", "左图展示训练损失")

    if shutil.which("xelatex"):
        run("xelatex", "--version")
        for _ in range(2):
            run("xelatex", "-halt-on-error", "-interaction=nonstopmode",
                "-output-directory=examples", "examples/report.tex")
    else:
        # Tectonic resolves inputs beside the main document.
        shutil.copyfile(root / "alethic.cls", root / "examples/alethic.cls")
        run("tectonic", "--version")
        run("tectonic", "--keep-logs", "--reruns", "1", "examples/report.tex")
    check_pdf(root / "examples/report.pdf", "分类模型训练简报", "评估方法", "结果说明")

    print(f"Matplotlib {matplotlib.__version__}")
    run(sys.executable, "-m", "examples.plot")
    check_pdf(root / "dist/example-plot.pdf", "Epoch", "Training loss", "SGD", "Adam")
    check_svg(root / "dist/example-plot.svg")
