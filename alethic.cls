%% Alethic Insight · Print D.3   |   UTF-8, XeLaTeX, TeX Live 2024+
%% Place this file beside your .tex file. Compile twice with xelatex.
%% Dependencies: xeCJK, zhnumber, fontspec, geometry, titlesec, caption,
%% fancyhdr, graphicx, xcolor, booktabs, amsmath and hyperref.
%% Optional fixcmex supports fractional point sizes in math.
%% Preferred fonts: Source Han Serif SC Medium/Bold, Source Han Sans SC Regular/Bold,
%% Ysabeau Office and Source Sans 3 (install regular and bold).
%%
%% Minimal example / 最小示例
%%   \documentclass[experiments]{alethic}
%%   \title{从鸢尾花分类到漫画头像生成}
%%   \category{深度学习课程实验}
%%   \author{作者姓名}
%%   \affiliation{单位名称}
%%   \runningtitle{深度学习实验报告}
%%   \summary{简介、研究问题与主要发现。}
%%   \begin{document}
%%   \maketitle
%%   \section{研究方法}
%%   记录第\anum{15}轮的损失。正文可混排 English 和中文。
%%   \end{document}
%%
%% Default sections use Arabic numbers. [experiments] yields 实验一, 实验二 ...
%% Use \opening{...} before \maketitle for a full-width lead section or chart.
%% Inside it use \includegraphics[width=\linewidth]{plot.pdf} and
%% \captionof{figure}{...}, never a floating figure. After it, use figure
%% or figure* (full width, normally at the top of a following page).
%% Optional [onecolumn] keeps all content full width. \maketitle[摘要] is
%% shorthand for \summary{摘要}\maketitle. Do not use both for different texts.
\NeedsTeXFormat{LaTeX2e}[2022-06-01]
\ProvidesClass{alethic}[2026/12/25 v0.2.4 Alethic Insight Print D.3]
\RequirePackage{iftex}
\RequireXeTeX
\newif\ifAI@experiments
\newif\ifAI@single
\DeclareOption{experiments}{\AI@experimentstrue}
\DeclareOption{onecolumn}{\AI@singletrue}
\DeclareOption{twocolumn}{\AI@singlefalse}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\RequirePackage{fix-cm}
\LoadClass[a4paper,10pt]{article}
\RequirePackage{fontspec,xeCJK,zhnumber,amsmath}
\IfFileExists{fixcmex.sty}{\RequirePackage{fixcmex}}{}
\RequirePackage[margin=13.5mm,top=20mm,bottom=18mm,headheight=16bp,headsep=12bp,footskip=24bp]{geometry}
\RequirePackage{graphicx,booktabs,titlesec,caption,fancyhdr}
\RequirePackage[table]{xcolor}
\RequirePackage[unicode,hidelinks]{hyperref}
\definecolor{AIInk}{HTML}{151627}
\definecolor{AISecondary}{HTML}{30384D}
\definecolor{AIAccent}{HTML}{3D58D1}
\definecolor{AIDivider}{HTML}{C2C2C7}
\definecolor{AIFrame}{HTML}{80869A}
\definecolor{AITable}{HTML}{4C5779}
\hypersetup{colorlinks=true,allcolors=AIAccent}
\IfFontExistsTF{Ysabeau Office}
  {\setmainfont{Ysabeau Office}}
  {\ClassWarningNoLine{alethic}{Ysabeau Office unavailable. Using Latin Modern Roman}}
\IfFontExistsTF{Source Sans 3}
  {\setsansfont{Source Sans 3}}
  {\ClassWarningNoLine{alethic}{Source Sans 3 unavailable. Using Latin Modern Sans}}
%% Select a pair together so that a missing Bold face cannot break fontspec.
\newcommand{\AI@ifpair}[4]{%
  \IfFontExistsTF{#1}{\IfFontExistsTF{#2}{#3}{#4}}{#4}}
\AI@ifpair{Source Han Serif SC Medium}{Source Han Serif SC Bold}
  {\setCJKmainfont[BoldFont={Source Han Serif SC Bold}]{Source Han Serif SC Medium}}
  {\ClassWarningNoLine{alethic}{Install Source Han Serif SC Medium and Bold for D.3}
   \AI@ifpair{Noto Serif CJK SC}{Noto Serif CJK SC Bold}
     {\setCJKmainfont[BoldFont={Noto Serif CJK SC Bold}]{Noto Serif CJK SC}}
     {\setCJKmainfont[BoldFont=FandolSong-Bold.otf]{FandolSong-Regular.otf}}}
\AI@ifpair{Source Han Sans SC}{Source Han Sans SC Bold}
  {\setCJKsansfont[BoldFont={Source Han Sans SC Bold}]{Source Han Sans SC}}
  {\ClassWarningNoLine{alethic}{Install Source Han Sans SC Regular and Bold for D.3}
   \AI@ifpair{Noto Sans CJK SC}{Noto Sans CJK SC Bold}
     {\setCJKsansfont[BoldFont={Noto Sans CJK SC Bold}]{Noto Sans CJK SC}}
     {\setCJKsansfont[BoldFont=FandolHei-Bold.otf]{FandolHei-Regular.otf}}}
\xeCJKsetup{CJKecglue={\hskip .1625em plus .03em minus .02em}}
%% Numeric runs between Han characters. Keep the neighbours together.
\newcommand{\anum}[1]{\nobreak\hspace{.125em}\mbox{#1}\nobreak\hspace{.125em}}
\setlength{\columnsep}{5mm}
\setlength{\parindent}{0pt}
\setlength{\parskip}{3bp}
\setlength{\textfloatsep}{10bp plus 2bp minus 2bp}
\setlength{\dbltextfloatsep}{10bp plus 2bp minus 2bp}
\setlength{\intextsep}{9bp plus 2bp minus 2bp}
\setlength{\emergencystretch}{1em}
\renewcommand{\normalsize}{\@setfontsize\normalsize{10bp}{16.5bp}%
  \abovedisplayskip=7bp plus 2bp minus 2bp
  \belowdisplayskip=\abovedisplayskip
  \abovedisplayshortskip=3bp \belowdisplayshortskip=5bp}
\normalsize
\raggedbottom
\newcommand{\AI@category}{}
\newcommand{\AI@affiliation}{}
\newcommand{\AI@summary}{}
\newcommand{\AI@opening}{}
\newcommand{\AI@running}{Alethic Insight}
\newcommand{\AI@label}{Article}
\newcommand{\AI@foot}{Alethic Insight}
\author{}
\newcommand{\category}[1]{\gdef\AI@category{#1}}
\newcommand{\affiliation}[1]{\gdef\AI@affiliation{#1}}
\newcommand{\summary}[1]{\gdef\AI@summary{#1}}
\newcommand{\opening}[1]{\gdef\AI@opening{#1}}
\newcommand{\runningtitle}[1]{\gdef\AI@running{#1}}
\newcommand{\articlelabel}[1]{\gdef\AI@label{#1}}
\newcommand{\footertext}[1]{\gdef\AI@foot{#1}}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\sffamily\bfseries\fontsize{12bp}{14bp}\selectfont\color{AIAccent}\AI@label}
\fancyhead[R]{\sffamily\bfseries\fontsize{9bp}{12bp}\selectfont\color{AIInk}\AI@running}
\fancyfoot[L]{\sffamily\fontsize{8.5bp}{11bp}\selectfont\color{AISecondary}\AI@foot}
\fancyfoot[R]{\sffamily\fontsize{10bp}{12bp}\selectfont\color{AIInk}\thepage}
\renewcommand{\headrulewidth}{.5bp}
\renewcommand{\footrulewidth}{.35bp}
\let\AI@headrule\headrule
\let\AI@footrule\footrule
\renewcommand{\headrule}{{\color{AIAccent}\AI@headrule}}
\renewcommand{\footrule}{{\color{AIDivider}\AI@footrule}}
\newcommand{\AI@prefix}{\ifAI@experiments 实验\zhnum{section}\else\thesection\fi}
\titleformat{\section}{\sffamily\bfseries\fontsize{15bp}{21bp}\selectfont\color{AIInk}}{\textcolor{AIAccent}{\AI@prefix}}{1em}{}
\titleformat{\subsection}{\sffamily\bfseries\fontsize{13bp}{18bp}\selectfont\color{AIInk}}{}{0pt}{}
\titleformat{\subsubsection}{\sffamily\bfseries\fontsize{11bp}{16bp}\selectfont\color{AIInk}}{}{0pt}{}
\setcounter{secnumdepth}{1}
\titlespacing*{\section}{0pt}{10bp}{5bp}
\titlespacing*{\subsection}{0pt}{9bp}{4bp}
\titlespacing*{\subsubsection}{0pt}{6bp}{3bp}
\renewcommand{\figurename}{图}
\renewcommand{\tablename}{表}
\renewcommand{\refname}{参考文献}
%% D.3 captions, sample rows and prompt text
%% Example: \caption{\aicaptiontitle{训练过程}两个模型的验证准确率。}
\DeclareCaptionFont{aiLabel}{\sffamily\bfseries\fontsize{9bp}{13bp}\selectfont\color{AIInk}}
\DeclareCaptionFont{aiText}{\sffamily\mdseries\fontsize{8.5bp}{13bp}\selectfont\color{AISecondary}}
\DeclareCaptionLabelSeparator{aiSep}{\hspace{4bp}}
\captionsetup{hypcap=false,font=aiText,labelfont=aiLabel,labelsep=aiSep,justification=raggedright,singlelinecheck=false,skip=6bp}
\captionsetup[table]{position=above}
\DeclareRobustCommand{\aicaptiontitle}[1]{{\sffamily\bfseries\fontsize{9bp}{13bp}\selectfont\color{AIInk}#1}\hspace{4bp}}
\newcommand{\airowlabel}[1]{{\sffamily\bfseries\fontsize{10bp}{15bp}\selectfont\color{AIInk}#1}}
\newcommand{\aipromptlabel}[1]{{\sffamily\bfseries\fontsize{9bp}{16.5bp}\selectfont\color{AIAccent}#1}\hspace{4bp}}
\newcommand{\aipromptdescription}[1]{{\rmfamily\fontsize{10.5bp}{16.5bp}\selectfont#1\par}}
\setlength{\heavyrulewidth}{.5bp}
\setlength{\lightrulewidth}{.35bp}
%% Use \atable before tabular, then \atablehead{...} in each heading cell.
\newcommand{\atable}{\sffamily\fontsize{8.5bp}{16.1bp}\selectfont\color{AIInk}%
  \arrayrulecolor{AITable}\setlength{\tabcolsep}{3bp}\renewcommand{\arraystretch}{1}}
\newcommand{\atablehead}[1]{\rule[-4.83bp]{0pt}{16.6bp}\textbf{#1}}
\newcommand{\AI@front}{%
  \par\vspace*{8bp}\begingroup\setlength{\parskip}{0pt}%
  {\raggedright\sffamily\bfseries\fontsize{27bp}{34bp}\selectfont\color{AIInk}\@title\par}%
  \vskip 9bp{\color{AIDivider}\hrule height .35bp}\vskip 13bp
  \noindent\begin{minipage}[t]{43mm}
    \raggedright\sffamily\color{AISecondary}\fontsize{8.5bp}{13bp}\selectfont
    \ifx\AI@category\@empty\else
      {\bfseries\fontsize{10bp}{14bp}\selectfont\color{AIAccent}\AI@category\par}\vskip 5bp
    \fi
    \let\and\par \@author\par\AI@affiliation\par
  \end{minipage}\hspace{5mm}%
  \begin{minipage}[t]{\dimexpr\textwidth-48mm\relax}
    \rmfamily\mdseries\fontsize{11bp}{18bp}\selectfont\color{AIInk}\AI@summary\par
  \end{minipage}\par\vskip 4bp
  \endgroup
  \ifx\AI@opening\@empty\else\AI@opening\par\vspace{6bp}\fi}
\RenewDocumentCommand{\maketitle}{o}{%
  \IfValueT{#1}{\summary{#1}}%
  \ifAI@single\AI@front\else\twocolumn[{\AI@front}]\fi
  \thispagestyle{fancy}\@thanks}
\AtBeginDocument{\color{AIInk}}
\endinput
