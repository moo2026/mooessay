"""比对两份本地 UTF-8 录文。只列候选，不自动改稿。"""
import argparse
import difflib
import json
from pathlib import Path

QUOTES = "「」『』“”‘’"


def stream(text):
    positions = [i for i, char in enumerate(text) if "一" <= char <= "鿿"]
    return "".join(text[i] for i in positions), positions + [len(text)]


def compare(text, other):
    x, ix = stream(text)
    y, iy = stream(other)
    blocks = [m for m in difflib.SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks()
              if m.size >= 4]
    for prev, cur in zip(blocks, blocks[1:]):
        a, b = prev.a + prev.size, prev.b + prev.size
        if max(cur.a - a, cur.b - b) > 60:
            continue
        matcher = difflib.SequenceMatcher(None, x[a:cur.a], y[b:cur.b], autojunk=False)
        for op, i, j, u, v in matcher.get_opcodes():
            if op != "equal" and max(j - i, v - u) <= 11:
                yield ("文字", ix[a+i], x[a+i:a+j], y[b+u:b+v])
    for a, b, size in blocks:
        for k in range(1, size):
            left = text[ix[a+k-1]+1:ix[a+k]]
            right = other[iy[b+k-1]+1:iy[b+k]]
            if left != right and any(c in QUOTES for c in left + right):
                yield ("引号", ix[a+k-1]+1, left, right)


def check_quotes(text):
    stack = []
    for i, c in enumerate(text):
        if c in "「『":
            stack.append((i, c))
        elif c in "」』":
            if not stack or stack[-1][1] != {"」": "「", "』": "『"}[c]:
                yield i, c
            else:
                stack.pop()
    yield from stack


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("primary", type=Path)
    cli.add_argument("reference", type=Path)
    args = cli.parse_args()
    main = args.primary.read_text(encoding="utf-8-sig")
    ref = args.reference.read_text(encoding="utf-8-sig")
    for item in compare(main, ref):
        print(json.dumps(item, ensure_ascii=False))
    for pos, mark in check_quotes(main):
        print(json.dumps(["未配对", pos, mark], ensure_ascii=False))
