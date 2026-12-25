<p align="center">
  <img src="masthead.svg" width="100%" alt="MooEssay · 拾叶｜《中国新文学大系（1917—1927）》散文两集" />
</p>

<p align="center">赵家璧 总主编　·　上海良友图书印刷公司 印行</p>

<p align="center">
  <a href="https://github.com/moo2026/mooessay/releases/download/V09/MooEssay-Sanwen-1-V09.epub"><img src="sanwen-1.svg" width="36%" alt="下载《散文一集》EPUB，第六集，周作人编选" /></a>　　<a href="https://github.com/moo2026/mooessay/releases/download/V09/MooEssay-Sanwen-2-V09.epub"><img src="sanwen-2.svg" width="36%" alt="下载《散文二集》EPUB，第七集，郁达夫编选" /></a>
</p>

<p align="center">
  <strong>点击封面下载 EPUB</strong>　·　简体横排校读版 V09<br />
  <a href="https://github.com/moo2026/mooessay/releases/download/V09/MooEssay-Sanwen-1-V09.epub">散文一集</a>　｜　<a href="https://github.com/moo2026/mooessay/releases/download/V09/MooEssay-Sanwen-2-V09.epub">散文二集</a>　｜　<a href="catalog.csv">两集篇目</a>　｜　<a href="COLLATION.md">校勘记</a>
</p>

## 同读一夜秦淮

翻到《散文一集》第 229 页，再翻到《散文二集》第 367 页，会遇见两篇同题的《桨声灯影里的秦淮河》。一篇出自俞平伯，一篇出自朱自清。同一条河，同一次夜游，分在两册，正好对读。

## 版本与篇目

MooEssay · 拾叶 收录《中国新文学大系（1917—1927）》第一辑的散文两集。第六集由周作人编选，第七集由郁达夫编选。封面依原书风貌重绘，页首的《播种者》取自二集书名页的重绘插图。

| 卷次 | 编选 | 目录项（含导言） | 原页锚点 |
| --- | --- | ---: | ---: |
| 第六集《散文一集》 | 周作人 | 72 | 464 |
| 第七集《散文二集》 | 郁达夫 | 134 | 461 |

两册可随屏幕宽度重排，正文不显示原书页码。查原文时，可用阅读器的页码列表跳转，或按[篇目表](catalog.csv)找到主本 PDF 对应页。部分组文分节建目，目录项数与独立作品数不同。

<details>
<summary><strong>底本与页码</strong>　如何从篇名找到影印原页</summary>

一集主本未见独立版权页，印次未定。二集主本卷首载 1935 年 8 月 30 日初版。备本用来辨字和核对页序，未用来拼接整页。本项目不收续编，也未从其他选本移入篇目。

在篇目表中搜索《补破衣的老妇人》。二集正文第 400 页是主本 PDF 第 431 张。备本同一位置是第 427 张，却错收了《二马》的一页。此处须看主本。两份 PDF 总数相差四张，各张的去向见[逐页对照表](pages.csv)。

[四份影印来源与校验值](sources.json)　·　[主备本校勘记](COLLATION.md)

</details>

## 校读小记

两册据四份影印对读。先按竖栏和字格识读，再与同篇录文比对，遇到差异回看原栏。简体转换、横排引号和跨页分段涉及编辑判断，算法和模型分工见各册 AI 前言。

V09 重点复读了 [36 个篇章](review.csv)，记录 786 处修改，含标点、增删和字形。前版选段仍有 179 个汉字未能自动定位到原栏。全书尚未逐字人工校定，旧译名、夹注、引号与跨页断句尤需复读。如有勘误，欢迎在 [Issues](https://github.com/moo2026/mooessay/issues) 留下卷次、篇名、印刷页码和建议改法。

两册均通过 EPUBCheck。离线 EPUB.js 在 390 × 844 视口抽查了 50 个入口。未在 iPhone 或 Actually Read 真机验证。

[版本说明](https://github.com/moo2026/mooessay/releases/tag/V09)　·　[电子书校验值](SHA256SUMS)

<details>
<summary><strong>本地复核</strong>　校验电子书、比对录文与影印</summary>

使用 Python 3.11 或更高版本。在仓库根目录执行。以下两条命令只用标准库，把两册下载到当前目录即可核对文件、篇序、题头、署名、隐藏页标、内链、脚注回跳和角引号配对。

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

</details>

## 权利说明

本项目原创代码和说明采用 [MITNC-1.0](LICENSE)（[MIT + NO CLAUDE](https://github.com/the-shop/mitnc)）。该许可不涵盖两册 EPUB 中的原著、编选、原版图像或第三方材料。影印来源见各文件的维基共享资源页面。各篇权利状态未按地区逐一核定，使用或再发行时请另行确认。
