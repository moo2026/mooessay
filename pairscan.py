"""核验指定的四个本地 PDF，并按印刷页序比较主备两本。"""
import argparse
import csv
import functools
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
import pymupdf

ROOT = Path(__file__).resolve().parent
cv2.setNumThreads(1)


@functools.lru_cache(maxsize=4)
def doc(path):
    return pymupdf.open(path)


def render(path, n, width=1500):
    page = doc(path)[n - 1]
    scale = width / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)


def pairs():
    yield (6, '封面', '', 1, 1)
    yield (6, '背面', '', 471, 2)
    for n in range(2, 471):
        yield (6, '导言' if n <= 15 else '目次' if n <= 20 else '正文', n - (1 if n <= 15 else 15 if n <= 20 else 20), n, n + 1)
    yield (7, '封面', '', None, 1)
    for n, t in enumerate(['出版记载', '书名页', '公司信息', '导言扉页'], 1):
        yield (7, t, '', n, None)
    for n in range(5, 31):
        yield (7, '导言' if n <= 23 else '目次', n - (4 if n <= 23 else 23), n, n - 3)
    yield (7, '目次', 8, 31, None)
    for n in range(32, 473):
        yield (7, '正文', n - 31, n, n - 4)
    yield (7, '正文', 442, 473, None)
    yield (7, '背面', '', None, 469)


def compare(a, b):
    sift = cv2.SIFT_create(nfeatures=520, contrastThreshold=0.045)
    (x, u), (y, v) = [sift.detectAndCompute(t, None) for t in [a, b]]
    if u is None or v is None or min(len(x), len(y)) < 2:
        return (0, 0, 0, 0)
    matches = [m for m, k in cv2.FlannBasedMatcher(dict(algorithm=1, trees=3), dict(checks=26)).knnMatch(u, v, k=2) if m.distance < 0.79 * k.distance]
    if len(matches) < 3:
        return (len(matches), 0, 0, 0)
    l, r = map(np.float32, ([x[m.queryIdx].pt for m in matches], [y[m.trainIdx].pt for m in matches]))
    M, z = cv2.estimateAffine2D(l, r, ransacReprojThreshold=3)
    if M is None:
        return (len(matches), 0, 0, 0)
    cover = cv2.contourArea(cv2.convexHull(r[z.ravel() > 0])) / b.size
    w = cv2.warpAffine(a, M, (b.shape[1], b.shape[0]), borderValue=255)

    def tidy(t):
        return cv2.GaussianBlur(t, (5, 5), 1.1)[35:-46, 15:-15].astype(np.float32)
    score = cv2.matchTemplate(tidy(w), tidy(b), cv2.TM_CCOEFF_NORMED)[0, 0]
    return (len(matches), int(z.sum()), round(cover, 3), round(float(score), 4))


def check_sources(folder):
    for row in json.loads((ROOT / "sources.json").read_text(encoding="utf-8")):
        path = folder / row["file"]
        with path.open("rb") as fp:
            if hashlib.file_digest(fp, "sha256").hexdigest() != row["sha256"]:
                raise ValueError(f"{path.name} SHA-256 不符")
        if len(doc(path)) != row["pages"]:
            raise ValueError(f"{path.name} 页数不符")


def scan(folder):
    check_sources(folder)
    for v, section, page, n, m in pairs():
        scores = [""] * 4
        if n and m:
            cv2.setRNGSeed(v * 1000 + n)
            a = render(folder / f"{v}.pdf", n, 364)
            if v == 7 and n < 24:
                a = a[:347, :227]
            b = render(folder / f"{v}-ref.pdf", m, 364)
            scores = compare(a, b)
        yield [v, section, page, n, m, *scores]


if __name__ == "__main__":
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("集次 部分 印刷页序 主本PDF 备本PDF 特征候选 几何吻合点 覆盖比例 对齐相关".split())
    writer.writerows(scan(args.folder))
