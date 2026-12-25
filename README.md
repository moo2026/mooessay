# MooEssay · 拾叶｜《中国新文学大系（1917—1927）》散文两集

赵家璧总主编，上海良友图书印刷公司印行。这里收录第一辑第六集和第七集的简体横排校读本，以及查阅原页、对读异文和检查电子书的工具。

| V09 校读版 | 编选 | 目录项（含导言） | 原页锚点 |
| --- | --- | ---: | ---: |
| [下载《散文一集》EPUB](https://github.com/moo2026/mooessay/releases/download/V09/MooEssay-Sanwen-1-V09.epub) | 周作人 | 72 | 464 |
| [下载《散文二集》EPUB](https://github.com/moo2026/mooessay/releases/download/V09/MooEssay-Sanwen-2-V09.epub) | 郁达夫 | 134 | 461 |

[版本说明](https://github.com/moo2026/mooessay/releases/tag/V09) · [篇目与页码](catalog.csv) · [影印来源](sources.json) · [校勘记](COLLATION.md) · [文件校验值](SHA256SUMS)

两册可重排，封面用 SVG 重绘。阅读时页码隐藏，查原文可从阅读器的页码列表跳转，或按篇目表找主本 PDF。部分组文分节建目，目录项数与独立作品数不同。

## 从一篇文章找到原页

在[篇目表](catalog.csv)中搜索《补破衣的老妇人》。二集正文第 400 页是主本 PDF 第 431 张。备本同一位置是第 427 张，却错收了《二马》的一页。此处须看主本。两份 PDF 总数相差四张，各张的去向见[逐页对照表](pages.csv)。

一集主本未见独立版权页，印次未定。二集主本卷首载 1935 年 8 月 30 日初版。备本用来辨字和核对页序，未用来拼接整页。本项目不收续编，也未从其他选本移入篇目。

## 校读进度

两册据四份影印对读。先按竖栏和字格识读，再与同篇录文比对，遇到差异回看原栏。简体转换、横排引号和跨页分段涉及编辑判断，算法和模型分工见各册 AI 前言。

V09 在前版基础上重点复读 [36 个篇章](review.csv)，记录 786 处修改，含标点、增删和字形。前版选段仍有 179 个汉字未能自动定位到原栏。全书尚未逐字人工校定，旧译名、夹注、引号与跨页断句尤需复读。发现问题可在 [Issues](https://github.com/moo2026/mooessay/issues) 留下卷次、篇名、印刷页码和建议改法。

两册均通过 EPUBCheck。离线 EPUB.js 在 390 × 844 视口抽查了 50 个入口。未在 iPhone 或 Actually Read 真机验证。

## 本地复核

使用 Python 3.11 或更高版本。在仓库根目录执行。前两项只用标准库，把两册下载到当前目录即可核对文件、篇序、题头、署名、隐藏页标、内链、脚注回跳和角引号配对。

```sh
python3 -m unittest -v
python3 verify.py --sha256 MooEssay-Sanwen-1-V09.epub MooEssay-Sanwen-2-V09.epub
```

比对两份同篇 UTF-8 文本时，先自行统一繁简。脚本按基本汉字匹配连续片段，列出匹配段之间的短异文及段内引号差别。偏移从 0 开始。首尾、长段缺失、罕见字与外文须另查。输出只供复读，原文件不变。

```sh
python3 collate.py primary.txt reference.txt
```

影印检查另需安装依赖。按 [sources.json](sources.json) 中的文件名将四册影印放在本地 sources 目录。脚本核验 SHA-256 和页数后，用 SIFT、FLANN 与 RANSAC 对齐主备页图。相似度用于查找错页，不能证明两页文字相同。不同环境数值可能略有差异，二集主本第 443 张有已知解码黑带。

```sh
python3 -m pip install -r requirements.txt
python3 pairscan.py sources > measured.csv
python3 columns.py sources 6 21
python3 columns.py sources 7 32 --model PP-OCRv6_rec_small.onnx
```

最后两条按主本 PDF 张号定位竖栏，输出从右到左的栏框和字格序号。坐标以校斜后宽 1500 像素的图像为准。指定本地模型时另输出两种 OCR 草稿。模型可从 RapidOCR 3.10.1 的 models 目录取得。仓库未附原扫描、模型或中间录文，只提供校勘与复核工具，不能从四份扫描自动重建全部人工取舍。

## 权利说明

本项目原创代码和说明采用 [MITNC-1.0](LICENSE)（[MIT + NO CLAUDE](https://github.com/the-shop/mitnc)）。该许可不涵盖两册 EPUB 中的原著、编选、原版图像或第三方材料。影印来源见各文件的维基共享资源页面。各篇权利状态未按地区逐一核定，使用或再发行时请另行确认。
