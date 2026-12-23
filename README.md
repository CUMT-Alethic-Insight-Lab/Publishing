# Alethic Insight Publishing

Print D.3（v0.2.3）提供 A4 中英混排的研究报告模板和绘图样式。Word 与 XeLaTeX 模板采用相同的版面规格，可用 Matplotlib 产出适合插入正文的矢量图。

## Word

双击 [alethic.dotx](alethic.dotx) 新建文稿。模板内含可替换的模拟报告。保留标题区和双栏正文之间的分节符，用 **AI Figure Label** 和 **Caption** 排图题与图注，用 **AI Table** 和 **AI Table Head** 排表格。

## XeLaTeX

使用 XeLaTeX 并安装包含 `xeCJK`、`zhnumber` 的 TeX 发行版。将 [alethic.cls](alethic.cls) 放到文稿旁，或在本仓目录直接编译 [示例](examples/report.tex)。

```sh
xelatex -halt-on-error -output-directory=examples examples/report.tex
xelatex -halt-on-error -output-directory=examples examples/report.tex
```

Word 和 XeLaTeX 的参考字体为思源宋体 SC Medium、思源黑体 SC Regular/Bold、Ysabeau Office 和 Source Sans 3。请另行安装字体。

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

第一条命令检查设计参数引用、版本和 Word 模板结构。第二条命令生成并校验 `dist/Alethic-Publishing-D3-0.2.3.zip`。版本变更见 [CHANGELOG](CHANGELOG.md)。

## 许可

项目源码采用 [MIT](LICENSE)。仓库文档与示例说明采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。第三方字体、软件和资产按各自许可使用。
