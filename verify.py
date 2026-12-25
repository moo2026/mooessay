"""检查本项目 V09 的目录、署名、栏外页标、脚注和角引号。"""
import argparse
import csv
import hashlib
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_STORED

from collate import check_quotes

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify(path, volume):
    catalog = [r for r in rows("catalog.csv") if r["卷次"] == str(volume)]
    expected = [r["EPUB锚点"] for r in catalog]
    pages = [r for r in rows("pages.csv") if r["集次"] == str(volume)
             and r["部分"] in ("导言", "正文")]
    labels = {"p" + r["主本PDF"]: ("导言" if r["部分"] == "导言" else "") + r["印刷页序"]
              for r in pages}
    with ZipFile(path) as z:
        require(z.testzip() is None and z.namelist()[0] == "mimetype", "ZIP")
        require(z.getinfo("mimetype").compress_type == ZIP_STORED and
                z.read("mimetype") == b"application/epub+zip", "mimetype")
        package = ET.fromstring(z.read("EPUB/package.opf"))
        items = {i.get("id"): i.get("href") for i in package.findall(".//{*}item")}
        spine = [items[i.get("idref")] for i in package.findall(".//{*}itemref")]
        require([s for s in spine if s.startswith("a")] ==
                [s.split("#")[0] for s in expected], "阅读顺序")
        for name in items.values():
            require("EPUB/" + name in z.namelist(), name)
        docs = {s: ET.fromstring(z.read("EPUB/" + s)) for s in spine}
    targets = {}
    for name, doc in docs.items():
        ids = [e.get("id") for e in doc.iter() if e.get("id")]
        require(len(ids) == len(set(ids)), name + " 重复 id")
        targets[name] = set(ids)
    seen, links, notes = [], [], 0
    for name, doc in docs.items():
        for el in doc.iter():
            if el.get("class") == "pg":
                key = el.get("id")
                require(el.get("title") == labels[key] and not "".join(el.itertext())
                        and el.get("aria-hidden") == "true", name + " 页标 " + key)
                seen.append(key)
                links.append(name + "#" + key)
            href = el.get("href") or el.get("src")
            if not href or href.startswith("https://"):
                continue
            target, sep, fragment = href.partition("#")
            target = target or name
            require(target in items.values() and (not sep or fragment in targets[target]), href)
            if el.get("role") == "doc-noteref":
                foot = docs[target].find(f'.//*[@id="{fragment}"]')
                back = foot.find(".//{*}a")
                require(back is not None and back.get("href") == "#" + el.get("id"), href)
                notes += 1
    require(seen == list(labels), "原页顺序")
    toc, index = docs["nav.xhtml"].findall(".//{*}nav")
    require(links == [a.get("href") for a in index.findall(".//{*}a")], "页码索引")
    require(expected == [a.get("href") for a in toc.findall(".//{*}a")
                         if "#" in a.get("href")], "目录")
    for row in catalog:
        name = row["EPUB锚点"].split("#")[0]
        doc = docs[name]
        require(doc.find(".//{*}h1").text == row["电子版题头"], name + " 题头")
        if not (volume == 6 and name[:4] in ("a053", "a054", "a055", "a056")):
            require(doc.find('.//*[@class="author"]').text == row["作者"], name + " 署名")
        text = "".join(doc.find("{*}body").itertext())
        require("〔待核〕" not in text and not list(check_quotes(text)), name + " 占位或引号")
    require(notes == {6: 8, 7: 2}[volume], "注数")
    return len(catalog), len(seen), notes


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("books", type=Path, nargs=2, metavar="EPUB", help="先一集，后二集")
    cli.add_argument("--sha256", action="store_true", help="同时核对发行文件指纹")
    args = cli.parse_args()
    sums = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for v, book in enumerate(args.books, 6):
        if args.sha256:
            require(hashlib.sha256(book.read_bytes()).hexdigest() == sums[v-6].split()[0],
                    book.name + " SHA-256")
        count, pages, notes = verify(book, v)
        print(f"第{v}集  {count} 个目录项  {pages} 个隐藏页标  {notes} 条双向注")
