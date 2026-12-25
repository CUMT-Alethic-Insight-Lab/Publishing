# Alethic Insight Publishing

Print D.3（v0.2.4）提供 A4 中英混排的研究报告模板和绘图样式。Word 与 XeLaTeX 模板采用相同的版面规格，可用 Matplotlib 产出适合插入正文的矢量图。

## Word

双击 [alethic.dotx](alethic.dotx) 新建文稿。模板内含可替换的模拟报告。保留标题区和双栏正文之间的分节符，用 **AI Figure Label** 和 **Caption** 排图题与图注，用 **AI Table** 和 **AI Table Head** 排表格。

## XeLaTeX

使用 XeLaTeX 并安装包含 `xeCJK`、`zhnumber` 的 TeX 发行版。将 [alethic.cls](alethic.cls) 放到文稿旁，或在本仓目录直接编译 [示例](examples/report.tex)。

```sh
xelatex -halt-on-error -output-directory=examples examples/report.tex
xelatex -halt-on-error -output-directory=examples examples/report.tex
```

Word 和 XeLaTeX 的参考字体为思源宋体 SC Medium/Bold、思源黑体 SC Regular/Bold、Ysabeau Office 和 Source Sans 3。请另行安装字体。XeLaTeX 分别检查宋体和黑体。任一所需字重缺失时，该系列改用 Noto Serif/Sans CJK SC，仍不齐时使用 TeX 发行版的 Fandol 宋体或黑体。拉丁字体缺失时使用 Latin Modern。回退会影响换行，交稿前请复核版面。

## Matplotlib

使用 Python 3.10 或更高版本与 Matplotlib 3.8 或更高版本。在本仓目录运行 [绘图示例](examples/plot.py)，生成 `dist/example-plot.pdf` 和 `dist/example-plot.svg`。

```sh
python -m pip install "matplotlib>=3.8"
python -m examples.plot
```

[alethic_plot.py](alethic_plot.py) 根据图宽设置字号，按系列键复用配色和点形，并在导出前检查成品尺寸。请将模块、[design-tokens.json](design-tokens.json) 和 [alethic.mplstyle](alethic.mplstyle) 放在同一目录。只使用 Matplotlib 样式时，在建图前调用 `plt.style.use("./alethic.mplstyle")`。绘图字体使用 Source Sans 3 与思源黑体 SC。

## 样式与打包

[design-tokens.json](design-tokens.json) 集中记录版面、字体、颜色及图表参数。绘图模块运行时读取它。改动参数后同步相应的 Word、XeLaTeX 和独立 Matplotlib 样式。

```sh
python scripts/package_release.py --check
python scripts/package_release.py
```

第一条命令检查所有输入非空、设计参数引用、版本、Word 单栏转双栏分节及图注。第二条命令生成 ZIP 并核对内容，不覆盖已有同名包。源码回归可运行 `python -m unittest discover -s tests`。

### 发布前实测 ZIP

在构建时的同一源码目录执行。将 LibreOffice 的 `soffice` 和 `xelatex` 加入 PATH。没有 `xelatex` 时可用 Tectonic，首次运行可能需联网下载 TeX 资源。仅渲染检查需要额外安装 PyMuPDF。

```sh
python -m pip install "matplotlib>=3.8" "PyMuPDF>=1.24.3"
python scripts/package_release.py --render dist/Alethic-Publishing-D3-0.2.4.zip
```

脚本核对 ZIP 清单及每个文件的内容，在新的 `dist/preflight-*/release/` 目录解压并运行示例。检查 LibreOffice 转出的 PDF 标题与图注、两遍 TeX 排版后的正文、绘图 PDF 标签和 SVG 可编辑文字。记录控制台中的渲染器版本、PDF 字体及 ZIP 的 SHA-256。LibreOffice 的结果不能保证 Microsoft Word 中的分页相同。版本变更见 [CHANGELOG](CHANGELOG.md)。

## 许可

项目源码采用 [MIT](LICENSE)。仓库文档与示例说明采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。第三方字体、软件和资产按各自许可使用。
