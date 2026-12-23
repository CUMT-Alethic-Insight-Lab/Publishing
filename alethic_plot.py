"""Alethic Insight / Print D.3. Python 3.10+, Matplotlib 3.8+.

Keep design-tokens.json and alethic.mplstyle next to this file.
Install Source Sans 3 and Source Han Sans SC for the reference rendering.
Prefer static TrueType faces for PDF. Some readers warn about CFF fonts
with Matplotlib's PDF backend. To supply a local, static CJK TrueType file,
set ALETHIC_CJK_FONT to its path. No fonts are redistributed here.
Importing this module does not change rcParams. use() and subplots() apply
the style globally. Use 'with matplotlib.rc_context():' for a local scope.

    import alethic_plot as ap
    fig, ax = ap.subplots(width="single", ratio=1.5)
    ax.plot([1, 2, 3], [4, 3, 1], label="Adam", **ap.series("adam"))
    ax.set(xlabel="Epoch", ylabel="Loss")
    ax.legend()
    ap.save(fig, "figures/loss")  # writes loss.pdf and loss.svg

    fig, axes = ap.subplots(1, 2, width="double", ratio=2.4,
                            series=["sgd", "adam"], panels=True)
    for ax in axes:
        ax.plot([0, 1], [0, 1])
        ax.plot([0, 1], [1, 0])
    ap.save(fig, "figures/comparison", strict=True)

Set markevery=... on dense curves. Order in a cycle is positional. Use
series(key) for stable line identity when the plotting order varies.
Native image artists remain raster. SVG text needs local display fonts.
"""
from __future__ import annotations

import json
import math
import os
import warnings
from pathlib import Path
from string import ascii_lowercase

import matplotlib as mpl
from matplotlib import font_manager as fm
from matplotlib import pyplot as plt
from matplotlib.text import Text

__all__ = ["use", "subplots", "save", "series", "sizes"]
_ROOT = Path(__file__).resolve().parent
_RAW = json.loads((_ROOT / "design-tokens.json").read_text(encoding="utf-8"))


def _resolve(x, trail=()):
    if isinstance(x, dict):
        return {k: _resolve(v, trail) for k, v in x.items()}
    if isinstance(x, list):
        return [_resolve(v, trail) for v in x]
    if isinstance(x, str) and x.startswith("{") and x.endswith("}"):
        path = x[1:-1]
        if path in trail:
            raise ValueError(f"Circular token {path}")
        value = _RAW
        for key in path.split("."):
            value = value[key]
        return _resolve(value, (*trail, path))
    return x


_T = _resolve(_RAW)
_P = _T["component"]["plot"]
_MARK = {"circle": "o", "triangle": "^", "square": "s", "cross": "P",
         "diamond": "D", "triangle-down": "v"}
_WIDTHS = {"single": _T["layout"]["columnMm"], "double": _T["layout"]["spanMm"]}


def series(key):
    """Line2D kwargs for fixed, sgd, momentum, adam, extra1 or extra2."""
    s = _P["series"][key]
    return dict(color=s["color"], marker=_MARK[s["marker"]],
                linestyle=(0, tuple(s["dashPt"])) if s["dashPt"] else "-")


def _cycle(keys):
    if isinstance(keys, str):
        keys = [keys]
    choices = [series(k) for k in keys]
    if not choices:
        raise ValueError("Provide at least one series key")
    return mpl.cycler(**{k: [s[k] for s in choices] for k in choices[0]})


def _fonts():
    names = {f.name for f in fm.fontManager.ttflist}
    cjk = os.getenv("ALETHIC_CJK_FONT")
    family = _P["labelFace"]["han"]
    if cjk:
        path = Path(cjk).expanduser().resolve(strict=True)
        if not any(Path(f.fname) == path for f in fm.fontManager.ttflist):
            fm.fontManager.addfont(path)
        family = fm.FontProperties(fname=str(path)).get_name()
        names.add(family)
    wanted = [_P["labelFace"]["latin"], family]
    fallback = ["DejaVu Sans", "Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC"]
    found = [name for name in wanted if name in names]
    if len(found) != len(wanted):
        warnings.warn("Missing D.3 fonts: " + ", ".join(n for n in wanted if n not in names)
                      + ". Check fallbacks and CJK glyph coverage.", stacklevel=3)
    return list(dict.fromkeys(found + [n for n in fallback if n in names])) or ["sans-serif"]


def sizes(profile="standard"):
    """Return font sizes in points. Use valuePt for numeric annotations."""
    if profile not in _P["profiles"]:
        raise ValueError("Choose compact, standard or wide")
    keys = ("labelPt", "tickPt", "legendPt", "titlePt", "valuePt",
            "panelLetterPt", "directLabelPt", "minimumPt")
    return {k: _P["profiles"][profile].get(k, _P[k]) for k in keys}


def use(profile="standard"):
    """Apply D.3 locally defined defaults to global rcParams."""
    size = sizes(profile)
    plt.style.use(str(_ROOT / "alethic.mplstyle"))
    mpl.rcParams.update({
        "font.family": _fonts(), "text.color": _P["numberColor"],
        "font.size": size["labelPt"], "axes.labelsize": size["labelPt"],
        "legend.fontsize": size["legendPt"], "legend.title_fontsize": size["legendPt"],
        "axes.titlesize": size["titlePt"],
        "axes.labelcolor": _P["labelColor"], "axes.edgecolor": _P["axis"]["color"],
        "axes.linewidth": _P["axis"]["widthPt"], "grid.color": _P["grid"]["color"],
        "grid.linewidth": _P["grid"]["widthPt"], "lines.linewidth": _P["strokePt"],
        "lines.markersize": _P["markerDiameterPt"],
        "axes.prop_cycle": _cycle(_P["defaultOrder"]),
        **{a + "tick.labelsize": size["tickPt"] for a in "xy"},
        **{a + "tick.color": _P["labelColor"] for a in "xy"},
    })


def subplots(nrows=1, ncols=1, *, width="single", ratio=1.5, panels=None,
             series=None, profile="auto", **kwargs):
    """Native plt.subplots return value. ratio = total width / total height.
    width accepts 'single', 'double', or a positive width in millimetres.
    Auto uses width / ncols. Override profile for uneven panels or insets.
    Pass panels=False to omit panel letters, or a list of custom labels.
    """
    mm = float(_WIDTHS.get(width, width))
    if not all(math.isfinite(v) and v > 0 for v in (mm, ratio)):
        raise ValueError("Width and ratio must be finite and positive")
    if "figsize" in kwargs:
        raise TypeError("Use width (mm) and ratio instead of figsize")
    count = nrows * ncols
    if panels is None:
        panels = count > 1
    labels = list(ascii_lowercase[:count]) if panels is True else list(panels or [])
    if labels and len(labels) != count:
        raise ValueError("Provide one panel label per Axes")
    cycle = _cycle(series) if series is not None else None
    if profile == "auto":
        if ncols < 1:
            raise ValueError("ncols must be positive")
        panel_mm = mm / ncols
        limits = _P["sizing"]
        profile = ("compact" if panel_mm < limits["compactBelowMm"] else
                   "wide" if panel_mm >= limits["wideFromMm"] else "standard")
    use(profile)
    fig, axes = plt.subplots(nrows, ncols, figsize=(mm/25.4, mm/25.4/ratio), **kwargs)
    for i, ax in enumerate(fig.axes):
        if cycle is not None:
            ax.set_prop_cycle(cycle)
        if labels:
            ax.set_title(labels[i], loc="left", weight="bold",
                         fontsize=sizes(profile)["panelLetterPt"], color=_P["numberColor"])
    return fig, axes


def _issues(fig):
    width = fig.get_figwidth() * 25.4
    if width > _WIDTHS["double"] + .1:
        yield f"{width:.1f} mm exceeds the D.3 text block"
    if fig.get_figheight() * 25.4 > 259:
        yield "Figure exceeds the live height of an A4 page"
    fig.canvas.draw()
    floor = _P["minimumPt"]
    visible = [t for t in fig.findobj(Text) if t.get_visible() and t.get_text().strip()]
    if any(t.get_fontsize() < floor for t in visible):
        yield f"Text smaller than {floor} pt at export size"
    if any(len(a.get_lines()) > len(_P["series"]) for a in fig.axes):
        yield "More lines than palette entries. Check repeated styles or split panels."
    if any(a.get_rasterized() for a in fig.findobj()):
        yield "Some artists request rasterization. Inspect the export."
    bbox = fig.get_tightbbox()
    if bbox and (min(bbox.x0, bbox.y0) < -.015 or
                 bbox.x1 > fig.get_figwidth() + .015 or bbox.y1 > fig.get_figheight() + .015):
        yield "Some content may fall outside the figure"


def save(fig, path, *, strict=False, formats=("pdf", "svg")):
    """Save at the original physical size. Existing output files are replaced.
    With strict=True, fail on preflight issues or missing glyphs before saving.
    This inspects Matplotlib artists, not the final printer or external fonts.
    """
    stem = Path(path)
    if stem.suffix.lower() in (".pdf", ".svg"):
        stem = stem.with_suffix("")
    if isinstance(formats, str):
        formats = (formats,)
    formats = tuple(formats)
    if not formats or not set(formats) <= {"pdf", "svg"}:
        raise ValueError("Choose pdf and/or svg")
    with warnings.catch_warnings(), mpl.rc_context({
        "savefig.bbox": "standard", "pdf.fonttype": 42, "svg.fonttype": "none"
    }):
        if strict:
            warnings.filterwarnings("error", message="Glyph .* missing from font.*")
        issues = list(_issues(fig))
        if strict and issues:
            raise ValueError(" / ".join(issues))
        for msg in issues:
            warnings.warn(msg, stacklevel=2)
        stem.parent.mkdir(parents=True, exist_ok=True)
        outputs = tuple(stem.parent / f"{stem.name}.{ext}" for ext in formats)
        for target in outputs:
            fig.savefig(target, bbox_inches=None)
        return outputs
