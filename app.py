import math
import random
import re
from collections import Counter

import pandas as pd
import streamlit as st

import algorithms as alg

st.set_page_config(page_title="الگوریتم‌ها", page_icon="🧮", layout="wide")

st.markdown(
    """
    <style>
    .stApp { direction: rtl; }
    .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label { text-align: right; }
    .stTextInput input { direction: ltr; text-align: left; }
    </style>
    """,
    unsafe_allow_html=True,
)

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫−", "01234567890123456789.-")


def parse_numbers(text):
    nums, bad = [], []
    for tok in re.split(r"[\s,،;؛]+", text.translate(_DIGITS).strip()):
        if not tok:
            continue
        try:
            v = float(tok)
            if not math.isfinite(v):
                raise ValueError
            nums.append(int(v) if v.is_integer() and abs(v) < 1e15 else v)
        except ValueError:
            bad.append(tok)
    return nums, bad


def is_int_like(x):
    return float(x).is_integer()


# ------------------------------------------------------------------ مرتب‌سازی‌ها
if "numbers" not in st.session_state:
    st.session_state.numbers = []
if "sort_result" not in st.session_state:
    st.session_state.sort_result = None


def page_sort(title, func, key):
    st.header(title)
    st.caption("اعداد را وارد کنید (یک عدد یا چند عدد با فاصله/ویرگول). لیست بین دو الگوریتم مرتب‌سازی مشترک است.")

    with st.form(f"add_{key}", clear_on_submit=True):
        text = st.text_input("عدد جدید", placeholder="مثلاً: 5  یا  8, 3, 12.5, -4")
        added = st.form_submit_button("➕ افزودن عدد")
    if added:
        nums, bad = parse_numbers(text)
        if bad:
            st.error("مقدار نامعتبر: " + "، ".join(bad))
        elif not nums:
            st.warning("چیزی وارد نشده است.")
        else:
            st.session_state.numbers.extend(nums)

    c1, c2 = st.columns(2)
    run = c1.button("▶ اجرای الگوریتم", type="primary", key=f"run_{key}")
    clear = c2.button("🗑 پاک کردن لیست", key=f"clear_{key}")

    if clear:
        st.session_state.numbers = []
        st.session_state.sort_result = None
        st.rerun()

    if run:
        if not st.session_state.numbers:
            st.warning("ابتدا چند عدد وارد کنید.")
        else:
            result, steps = func(st.session_state.numbers)
            st.session_state.sort_result = {
                "algo": key,
                "input": list(st.session_state.numbers),
                "sorted": result,
                "steps": steps,
            }

    st.subheader("لیست ورودی")
    if st.session_state.numbers:
        st.code(str(st.session_state.numbers), language="python")
    else:
        st.info("هنوز عددی وارد نشده است.")

    res = st.session_state.sort_result
    if res and res["algo"] == key and res["input"] == st.session_state.numbers:
        st.subheader("نتیجه")
        st.success("✅ " + str(res["sorted"]))
        if res["steps"]:
            with st.expander("مراحل", expanded=True):
                st.table(res["steps"])
        else:
            st.caption("لیست یک عضو دارد و نیازی به مرتب‌سازی نبود.")


# ------------------------------------------------------------------ TSP
def default_matrix(n, seed):
    if n == 4 and seed == 0:
        return [[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]]
    rnd = random.Random(seed * 100 + n)
    m = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            m[i][j] = m[j][i] = rnd.randint(1, 50)
    return m


def page_tsp():
    st.header("🚚 فروشنده دوره‌گرد (TSP)")
    st.caption("ماتریس فاصله‌ی بین شهرها را وارد کنید. روش حل: برنامه‌ریزی پویا (Held-Karp)، شروع و پایان از شهر ۱.")

    c1, c2 = st.columns([2, 1])
    n = int(c1.number_input("تعداد شهرها", min_value=2, max_value=12, value=4, step=1))
    if "tsp_seed" not in st.session_state:
        st.session_state.tsp_seed = 0
    if c2.button("🎲 ماتریس تصادفی"):
        st.session_state.tsp_seed += 1
    seed = st.session_state.tsp_seed

    labels = [str(i + 1) for i in range(n)]
    df = pd.DataFrame(default_matrix(n, seed), index=labels, columns=labels)
    edited = st.data_editor(df, key=f"tsp_{n}_{seed}")

    if st.button("▶ حل مسئله", type="primary", key="run_tsp"):
        if edited.isna().any().any():
            st.error("همه‌ی خانه‌های ماتریس باید عدد داشته باشند.")
            return
        dist = edited.astype(float).values.tolist()
        for i in range(n):
            dist[i][i] = 0.0
        cost, tour = alg.tsp_held_karp(dist)
        st.success(f"کمترین هزینه: {alg.fmt(cost)}")
        st.write("مسیر بهینه: " + " ← ".join(str(c + 1) for c in tour))
        legs = [
            {"از": a + 1, "به": b + 1, "هزینه": alg.fmt(dist[a][b])}
            for a, b in zip(tour, tour[1:])
        ]
        st.table(legs)


# ------------------------------------------------------------------ بلمن-فورد
def page_bf():
    st.header("🛣 بلمن-فورد (Bellman-Ford)")
    st.caption("کوتاه‌ترین مسیر از یک مبدأ؛ یال‌ها جهت‌دار هستند، وزن منفی مجاز است و دور منفی تشخیص داده می‌شود. رأس‌ها از ۰ شماره‌گذاری می‌شوند.")

    c1, c2 = st.columns(2)
    n = int(c1.number_input("تعداد رأس‌ها", min_value=2, max_value=15, value=5, step=1))
    source = int(c2.number_input("رأس مبدأ", min_value=0, max_value=n - 1, value=0, step=1))

    default = pd.DataFrame(
        [[0, 1, 6], [0, 2, 7], [1, 2, 8], [1, 3, 5], [1, 4, -4],
         [2, 3, -3], [2, 4, 9], [3, 1, -2], [4, 0, 2], [4, 3, 7]],
        columns=["از", "به", "وزن"],
    )
    edited = st.data_editor(default, num_rows="dynamic", key="bf_edges")

    if st.button("▶ اجرای الگوریتم", type="primary", key="run_bf"):
        rows = edited.dropna(how="all")
        if rows.isna().any().any():
            st.error("هر یال باید «از»، «به» و «وزن» داشته باشد.")
            return
        edges = []
        for u, v, w in rows[["از", "به", "وزن"]].itertuples(index=False):
            if not (is_int_like(u) and is_int_like(v)) or not (0 <= u < n and 0 <= v < n):
                st.error(f"شماره‌ی رأس باید عدد صحیح بین 0 و {n - 1} باشد (یال {int(u)}→{int(v)}).")
                return
            edges.append((int(u), int(v), float(w)))
        if not edges:
            st.warning("حداقل یک یال وارد کنید.")
            return

        dist, pred, rounds, neg = alg.bellman_ford(n, edges, source)

        if neg:
            st.error("⚠ دور منفیِ قابل‌دسترس از مبدأ وجود دارد؛ کوتاه‌ترین مسیر تعریف‌شده نیست.")
        else:
            table = []
            for v in range(n):
                p = alg.bf_path(pred, source, v) if dist[v] != alg.INF else None
                table.append(
                    {
                        "رأس": v,
                        "کمترین فاصله": alg.fmt(dist[v]),
                        "مسیر": " → ".join(map(str, p)) if p else "غیرقابل‌دسترس",
                    }
                )
            st.success("✅ کوتاه‌ترین مسیرها از رأس %d" % source)
            st.table(table)

        with st.expander("فاصله‌ها در هر دور", expanded=True):
            st.table([{"دور": r["دور"], **{f"رأس {i}": d for i, d in enumerate(r["فاصله‌ها"])}} for r in rounds])

        dot = ["digraph G {", "rankdir=LR;", "node [shape=circle, fontname=Arial];",
               f'{source} [shape=doublecircle];']
        for u, v, w in edges:
            dot.append(f'{u} -> {v} [label="{alg.fmt(w)}"];')
        dot.append("}")
        st.graphviz_chart("\n".join(dot))


# ------------------------------------------------------------------ کوله‌پشتی
def page_knapsack():
    st.header("🎒 کوله‌پشتی ۰ و ۱")
    st.caption("هر آیتم را یا کامل برمی‌داریم یا نه. وزن‌ها باید عدد صحیح غیرمنفی باشند.")

    cap = int(st.number_input("ظرفیت کوله‌پشتی", min_value=0, max_value=1000, value=5, step=1))
    default = pd.DataFrame(
        [["A", 2, 3], ["B", 3, 4], ["C", 4, 5], ["D", 5, 6]],
        columns=["نام", "وزن", "ارزش"],
    )
    edited = st.data_editor(default, num_rows="dynamic", key="ks_items")

    if st.button("▶ حل مسئله", type="primary", key="run_ks"):
        rows = edited.dropna(how="all")
        if rows[["وزن", "ارزش"]].isna().any().any():
            st.error("برای هر آیتم وزن و ارزش را وارد کنید.")
            return
        if rows.empty:
            st.warning("حداقل یک آیتم وارد کنید.")
            return
        names, weights, values = [], [], []
        for i, (nm, w, v) in enumerate(rows[["نام", "وزن", "ارزش"]].itertuples(index=False)):
            if not is_int_like(w) or w < 0:
                st.error(f"وزن آیتم {i + 1} باید عدد صحیح غیرمنفی باشد.")
                return
            names.append(str(nm) if pd.notna(nm) and str(nm).strip() else f"آیتم {i + 1}")
            weights.append(int(w))
            values.append(int(v) if is_int_like(v) else float(v))

        best, chosen, dp = alg.knapsack_01(weights, values, cap)
        st.success(f"بیشترین ارزش: {alg.fmt(best)}")
        if chosen:
            st.table(
                [{"آیتم": names[i], "وزن": weights[i], "ارزش": values[i]} for i in chosen]
            )
            st.write(f"مجموع وزن انتخاب‌شده: {sum(weights[i] for i in chosen)} از {cap}")
        else:
            st.info("هیچ آیتمی انتخاب نشد.")

        if cap <= 60:
            with st.expander("جدول برنامه‌ریزی پویا (سطر = تعداد آیتم‌های بررسی‌شده، ستون = ظرفیت)"):
                idx = ["بدون آیتم"] + names
                st.dataframe(pd.DataFrame(dp, index=idx, columns=range(cap + 1)))


# ------------------------------------------------------------------ هافمن
def page_huffman():
    st.header("🌳 کدگذاری هافمن")
    mode = st.radio("نوع ورودی", ["متن", "جدول فراوانی"], horizontal=True)

    freqs, text = None, None
    if mode == "متن":
        text = st.text_input("متن", value="abracadabra")
        if text:
            freqs = dict(Counter(text))
    else:
        default = pd.DataFrame(
            [["a", 45], ["b", 13], ["c", 12], ["d", 16], ["e", 9], ["f", 5]],
            columns=["نماد", "فراوانی"],
        )
        edited = st.data_editor(default, num_rows="dynamic", key="huff_table")

    if st.button("▶ ساخت درخت هافمن", type="primary", key="run_huff"):
        if mode == "جدول فراوانی":
            rows = edited.dropna(how="all")
            if rows.isna().any().any():
                st.error("برای هر نماد، نماد و فراوانی را وارد کنید.")
                return
            syms = [str(s) for s in rows["نماد"]]
            if len(set(syms)) != len(syms):
                st.error("نمادها باید تکراری نباشند.")
                return
            if (rows["فراوانی"] <= 0).any():
                st.error("فراوانی‌ها باید بزرگ‌تر از صفر باشند.")
                return
            freqs = {s: (int(f) if is_int_like(f) else float(f)) for s, f in zip(syms, rows["فراوانی"])}
        if not freqs:
            st.warning("ورودی خالی است.")
            return

        root, codes, steps = alg.huffman(freqs)

        table = [
            {"نماد": alg.show_sym(s), "فراوانی": alg.fmt(f), "کد هافمن": codes[s], "طول کد": len(codes[s])}
            for s, f in sorted(freqs.items(), key=lambda kv: (-kv[1], str(kv[0])))
        ]
        st.subheader("جدول کدها")
        st.table(table)

        total = sum(f * len(codes[s]) for s, f in freqs.items())
        st.write(f"مجموع وزنی طول کدها (هزینه‌ی هافمن): **{alg.fmt(total)}**")
        if text:
            fixed = 8 * len(text)
            st.write(f"با فرض ۸ بیت برای هر نویسه: {fixed} بیت  ←  با هافمن: {total} بیت  (صرفه‌جویی {100 * (1 - total / fixed):.1f}٪)")
            if len(text) <= 300:
                st.write("متن کدشده:")
                st.code("".join(codes[c] for c in text))

        if steps:
            with st.expander("مراحل ادغام", expanded=True):
                st.table(steps)
        st.subheader("درخت هافمن")
        st.graphviz_chart(alg.huffman_dot(root))


# ------------------------------------------------------------------ منو
MENU = {
    "مرتب‌سازی درجی": lambda: page_sort("🔢 مرتب‌سازی درجی (Insertion Sort)", alg.insertion_sort, "insertion"),
    "مرتب‌سازی سریع": lambda: page_sort("⚡ مرتب‌سازی سریع (Quick Sort)", alg.quick_sort, "quick"),
    "فروشنده دوره‌گرد": page_tsp,
    "بلمن-فورد": page_bf,
    "کوله‌پشتی ۰ و ۱": page_knapsack,
    "کدگذاری هافمن": page_huffman,
}

st.sidebar.title("📋 منو")
choice = st.sidebar.radio("الگوریتم را انتخاب کنید", list(MENU))
MENU[choice]()