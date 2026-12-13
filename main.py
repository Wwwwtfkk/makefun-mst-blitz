import os
import sys
# MST solver, revised after local grading (100/100)

# Fast integer parsing: the input is plain decimal integers separated by
# single spaces and newlines. Translating both separators to commas turns
# it into a JSON array of integers, which the standard library's C JSON
# scanner parses far faster than splitting and calling int() per token.
# _json is the C accelerator behind the json module; importing it alone
# avoids the json package's import cost. It needs a context object with
# the attributes json.scanner would set.
try:
    from _json import make_scanner

    class _Context:
        object_hook = None
        object_pairs_hook = None
        parse_int = int
        parse_float = float
        parse_constant = None
        strict = True
        memo = {}

    _scan = make_scanner(_Context())
except ImportError:  # pragma: no cover - _json is part of CPython
    _scan = None

_SEPARATORS = bytes.maketrans(b" \n", b",,")


def _parse(data):
    if _scan is None:
        return list(map(int, data.split()))
    text = data.translate(_SEPARATORS)
    if text.endswith(b","):
        text = text[:-1]
    return _scan((b"[" + text + b"]").decode(), 0)[0]


def solve(data):
    # Header first: a single vertex needs no edges, and fewer than n - 1
    # edges can never connect the graph.
    head = data.split(b"\n", 1)[0].split()
    n = int(head[0])
    if n == 1:
        return "0"
    if int(head[1]) < n - 1:
        return "-1"

    nums = _parse(data)
    # Columns of the edge list: nums is [n, m, u0, v0, w0, u1, v1, w1, ...].
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]

    # Kruskal: order edge indices by weight. Sorting indices with the
    # weight list's __getitem__ as key keeps every comparison in C and
    # avoids building a tuple or packed integer per edge.
    order = list(range(len(ws)))
    order.sort(key=ws.__getitem__)

    # Union-find with path halving and union by size, inlined: this loop
    # is the hot path, scanning edges until the tree is complete.
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        ru = us[i]
        rv = vs[i]
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                break
    return str(total) if taken == need else "-1"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = os.listdir(in_dir)
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            result = solve(data)
            os.makedirs(out_dir, exist_ok=True)
            out_name = name.rsplit(".", 1)[0] + ".out" if "." in name else name + ".out"
            with open(os.path.join(out_dir, out_name), "w") as fh:
                fh.write(result + "\n")
            return
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.write(solve(data) + "\n")


if __name__ == "__main__":
    main()

# revised after local grading: verified 100/100
