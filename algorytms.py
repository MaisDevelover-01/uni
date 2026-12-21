"""الگوریتم‌ها؛ بدون وابستگی به Streamlit تا جداگانه قابل تست باشند."""
import heapq
import itertools

INF = float("inf")


def fmt(x):
    """نمایش زیباتر اعداد (∞ و حذف .0)."""
    if isinstance(x, float):
        if x == INF:
            return "∞"
        if x == -INF:
            return "-∞"
        if x.is_integer():
            return int(x)
    return x


# ------------------------------------------------------------ ۱) مرتب‌سازی درجی
def insertion_sort(values):
    a = list(values)
    steps = []
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
        steps.append(
            {
                "مرحله": i,
                "عنصر درج‌شده": key,
                "بخش مرتب": str(a[: i + 1]),
                "بخش باقی‌مانده": str(a[i + 1:]),
            }
        )
    return a, steps


# ------------------------------------------------------------ ۲) مرتب‌سازی سریع
def quick_sort(values):
    """Quick Sort با افراز Lomuto (pivot = آخرین عنصر بازه)، بدون بازگشت."""
    a = list(values)
    steps = []
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = a[hi]
        i = lo - 1
        for j in range(lo, hi):
            if a[j] <= pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
        p = i + 1
        a[p], a[hi] = a[hi], a[p]
        steps.append(
            {
                "مرحله": len(steps) + 1,
                "بازه (اندیس)": f"{lo}..{hi}",
                "pivot": pivot,
                "جایگاه نهایی pivot": p,
                "آرایه بعد از افراز": str(a),
            }
        )
        stack.append((p + 1, hi))
        stack.append((lo, p - 1))
    return a, steps


# ------------------------------------------------------------ ۳) فروشنده دوره‌گرد
def tsp_held_karp(dist):
    """حل دقیق TSP با برنامه‌ریزی پویا (Held-Karp). شهر شروع = 0. مناسب n <= 12."""
    n = len(dist)
    if n == 1:
        return 0, [0, 0]
    full_mask = 1 << n
    dp = [[INF] * n for _ in range(full_mask)]
    parent = [[-1] * n for _ in range(full_mask)]
    dp[1][0] = 0
    for mask in range(1, full_mask):
        if not mask & 1:
            continue
        for j in range(n):
            cur = dp[mask][j]
            if cur == INF:
                continue
            for k in range(n):
                if mask & (1 << k):
                    continue
                nm = mask | (1 << k)
                c = cur + dist[j][k]
                if c < dp[nm][k]:
                    dp[nm][k] = c
                    parent[nm][k] = j
    last_mask = full_mask - 1
    best, last = INF, -1
    for j in range(1, n):
        c = dp[last_mask][j] + dist[j][0]
        if c < best:
            best, last = c, j
    path, mask, j = [], last_mask, last
    while j != 0:
        path.append(j)
        pj = parent[mask][j]
        mask ^= 1 << j
        j = pj
    return best, [0] + path[::-1] + [0]


# ------------------------------------------------------------ ۴) بلمن-فورد
def bellman_ford(n, edges, source):
    """edges: لیست (u, v, w). خروجی: dist, pred, rounds, negative_cycle"""
    dist = [INF] * n
    pred = [None] * n
    dist[source] = 0
    rounds = [{"دور": 0, "فاصله‌ها": [fmt(d) for d in dist]}]
    for r in range(1, n):
        changed = False
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                pred[v] = u
                changed = True
        rounds.append({"دور": r, "فاصله‌ها": [fmt(d) for d in dist]})
        if not changed:
            break
    neg = any(dist[u] != INF and dist[u] + w < dist[v] for u, v, w in edges)
    return dist, pred, rounds, neg


def bf_path(pred, source, target):
    path, cur = [target], target
    for _ in range(len(pred) + 1):
        if cur == source:
            return path[::-1]
        cur = pred[cur]
        if cur is None:
            return None
        path.append(cur)
    return None


# ------------------------------------------------------------ ۵) کوله‌پشتی ۰ و ۱
def knapsack_01(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = weights[i - 1], values[i - 1]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]
            if w <= c and dp[i - 1][c - w] + v > dp[i][c]:
                dp[i][c] = dp[i - 1][c - w] + v
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(i - 1)
            c -= weights[i - 1]
    chosen.reverse()
    return dp[n][capacity], chosen, dp


# ------------------------------------------------------------ ۶) هافمن
class Node:
    def __init__(self, freq, uid, symbol=None, left=None, right=None):
        self.freq, self.uid, self.symbol = freq, uid, symbol
        self.left, self.right = left, right


def show_sym(s):
    return {" ": "␣", "\n": "⏎", "\t": "⇥"}.get(s, str(s))


def _label(node):
    if node.symbol is not None:
        return f"{show_sym(node.symbol)}:{fmt(node.freq)}"
    return f"[{fmt(node.freq)}]"


def huffman(freqs):
    """freqs: dict نماد -> فراوانی (>0). خروجی: root, codes, steps"""
    counter = itertools.count()
    heap = []
    for sym, f in sorted(freqs.items(), key=lambda kv: (kv[1], str(kv[0]))):
        uid = next(counter)
        heapq.heappush(heap, (f, uid, Node(f, uid, symbol=sym)))
    steps = []
    if len(heap) == 1:
        root = heap[0][2]
        return root, {root.symbol: "0"}, steps
    while len(heap) > 1:
        f1, _, a = heapq.heappop(heap)
        f2, _, b = heapq.heappop(heap)
        uid = next(counter)
        parent = Node(f1 + f2, uid, left=a, right=b)
        steps.append(
            {
                "مرحله": len(steps) + 1,
                "فرزند چپ (0)": _label(a),
                "فرزند راست (1)": _label(b),
                "گره جدید": f"[{fmt(f1 + f2)}]",
            }
        )
        heapq.heappush(heap, (f1 + f2, uid, parent))
    root = heap[0][2]
    codes, stack = {}, [(root, "")]
    while stack:
        node, prefix = stack.pop()
        if node.symbol is not None:
            codes[node.symbol] = prefix
        else:
            stack.append((node.right, prefix + "1"))
            stack.append((node.left, prefix + "0"))
    return root, codes, steps


def _esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def huffman_dot(root):
    """درخت هافمن را به‌صورت متن Graphviz DOT برمی‌گرداند."""
    lines = ["digraph G {", "node [fontname=Arial];"]
    stack = [root]
    while stack:
        nd = stack.pop()
        if nd.symbol is not None:
            lab = f"{_esc(show_sym(nd.symbol))}\\n{fmt(nd.freq)}"
            lines.append(f'n{nd.uid} [label="{lab}", shape=box, style=filled, fillcolor="#bbf7d0"];')
        else:
            lines.append(f'n{nd.uid} [label="{fmt(nd.freq)}", shape=circle];')
            lines.append(f'n{nd.uid} -> n{nd.left.uid} [label="0"];')
            lines.append(f'n{nd.uid} -> n{nd.right.uid} [label="1"];')
            stack.append(nd.left)
            stack.append(nd.right)
    lines.append("}")
    return "\n".join(lines)