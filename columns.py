"""良友两集竖排栏位与字格定位。右栏在前，栏内自上而下。"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from pairscan import render


def runs(mask, gap=0):
    x = np.flatnonzero(mask)
    return [(int(a[0]), int(a[-1]) + 1) for a in np.split(x, np.flatnonzero(np.diff(x) > gap + 1) + 1) if len(a)]


def deskew(im, v, n):
    h, w = im.shape
    scale = 0.6 if v == 7 and n < 24 else 0.925 if v == 7 else 1
    pitch = 69.5 * scale
    small = cv2.resize(im, (500, round(h / 3)), interpolation=cv2.INTER_AREA)
    y, x = np.where(small < 195)
    sel = (y > h * 0.135 / 3) & (y < h * (0.59 if scale == 0.6 else 0.84) / 3) & (x > 18) & (x < (325 if scale == 0.6 else 482))
    x = x[sel]
    y = y[sel]

    def score(a):
        sums = np.bincount(np.rint(x + a * y).astype(int) + 50, minlength=600).astype(float)
        return np.sum(cv2.GaussianBlur(sums, (1, 7), 1.5) ** 2)
    a = max(np.arange(-0.037, 0.0371, 0.003), key=score)
    if abs(a) > 0.001:
        im = cv2.warpAffine(im, cv2.getRotationMatrix2D((w / 2, h / 2), np.arctan(a) * 180 / np.pi, 1), (w, h), borderValue=255)
    return (im, scale, a)


def layout(path, v, n):
    im, sc, a = deskew(render(path, n), v, n)
    h, w = im.shape
    pitch = 69.5 * sc
    b = im < 166
    b[:, :45] = False
    b[:, 1450:] = False
    if sc == 0.6:
        b[:, 990:] = False
    rr = runs(b.sum(1) > 21 * sc, round(13 * sc))
    rr = [(l, r) for l, r in rr if r - l > 80 * sc and l < h * 0.925 * sc]
    if not rr:
        return (im, [], 0, 0, pitch, a)
    y0, y1 = (rr[0][0], rr[-1][1])
    if y1 - y0 > 1940 * sc:
        y1 = y0 + round(1900 * sc)
    p = b[y0:y1].sum(0).astype(float)
    pr = cv2.GaussianBlur(p, (1, 71), pitch * 0.156).ravel()
    peaks = [int(i) for i in np.where((pr[1:-1] > pr[:-2]) & (pr[1:-1] >= pr[2:]) & (pr[1:-1] > 13 * sc))[0] + 1]
    xs = []
    for i in sorted(peaks, key=lambda i: -pr[i]):
        if all((abs(i - j) > pitch * 0.655 for j in xs)):
            xs.append(i)
    xs.sort(reverse=True)
    cols = []
    for j, x in enumerate(xs):
        x0 = round(x - pitch * 0.46)
        x1 = round(x + pitch * 0.46)
        if j:
            x1 = min(x1, (x + xs[j - 1]) // 2)
        if j + 1 < len(xs):
            x0 = max(x0, (x + xs[j + 1]) // 2)
        yy = np.flatnonzero(b[y0:y1, x0:x1].sum(1) > 2)
        if len(yy) < 12 * sc:
            continue
        st, ed = (y0 + int(yy[0]), y0 + int(yy[-1]) + 1)
        cols.append([x0, st, x1, ed])
    return (im, cols, y0, y1, pitch, a)


def grid(im, box, y0, p):
    x, y, r, b = box
    cell = p * 0.569
    a = im[:, x:r]
    sums = (a < 162).sum(1).astype(float)
    c = np.arange(49) * cell
    offsets = np.arange(-round(cell * 0.4), round(cell * 0.4) + 1)
    ix = np.rint(c[None, :] + offsets[:, None] + y0).astype(int).clip(1, len(sums) - 2)
    vals = sums[ix] + 0.5 * sums[ix - 1] + 0.5 * sums[ix + 1]
    d = offsets[(vals.sum(1) + abs(offsets) * 0.3).argmin()]
    lines = ix[d - offsets[0]]
    out = []
    for i, (l, k) in enumerate(zip(lines, lines[1:])):
        if l >= b or k <= y:
            continue
        piece = a[max(l, y):min(k, b)]
        h, w = piece.shape
        mask = piece < 165
        yy, xx = np.where(mask)
        if len(xx) < cell * 0.27:
            continue
        center = w // 2
        size = round(cell * 0.57)
        crop = piece[:, max(0, center - size):center + size]
        canvas = np.full((size * 2, size * 2), 255, np.uint8)
        o = (size * 2 - h) // 2
        canvas[o:o + h, :crop.shape[1]] = crop
        typ = ''
        if np.ptp(xx) < cell * 0.62 and np.ptp(yy) < cell * 0.62 and (len(xx) > cell * 0.55):
            contours, _ = cv2.findContours(mask.astype('uint8'), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            typ = '。' if any((cv2.contourArea(ct) > cell * cell * 0.019 for ct in contours)) and len(contours) > 1 else '，'
        out.append((i, typ, canvas))
    return out


def recognizer(model):
    import onnxruntime as ort
    ort.disable_telemetry_events()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    session = ort.InferenceSession(str(model), opts, providers=["CPUExecutionProvider"])
    chars = [""] + session.get_modelmeta().custom_metadata_map["character"].splitlines() + [" "]

    def read(line):
        width = max(20, round(48 * line.shape[1] / line.shape[0]))
        image = cv2.resize(line, (width, 48), interpolation=cv2.INTER_AREA)
        batch = np.zeros((1, 3, 48, ((width + 15) // 16) * 16), np.float32)
        batch[0, :, :, :width] = image.astype(np.float32) / 127.5 - 1
        scores = session.run(None, {session.get_inputs()[0].name: batch})[0][0]
        ids = scores.argmax(1)
        keep = np.flatnonzero((ids != 0) & (ids != np.r_[-1, ids[:-1]]))
        return "".join(chars[i] for i in ids[keep])
    return read


def analyze(folder, volume, page, model=None):
    if not 1 <= page <= {6: 471, 7: 473}[volume]:
        raise ValueError("超出主本 PDF 页码范围")
    image, boxes, top, _, pitch, _ = layout(folder / f"{volume}.pdf", volume, page)
    read = recognizer(model) if model else None
    for box in boxes:
        cells = grid(image, box, top, pitch)
        row = {"box": box, "slots": [i for i, _, _ in cells]}
        if read and cells:
            line = np.hstack([cv2.resize(g, (40, 40)) for _, _, g in cells])
            row["cells"] = read(line)
            x, y, right, bottom = box
            row["rotated"] = read(np.rot90(image[y:bottom, x:right]))
        yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("volume", type=int, choices=[6, 7])
    parser.add_argument("page", type=int, help="主本 PDF 张号，首张为 1")
    parser.add_argument("--model", type=Path, help="本地 PP-OCRv6_rec_small.onnx")
    for row in analyze(**vars(parser.parse_args())):
        print(json.dumps(row, ensure_ascii=False))
