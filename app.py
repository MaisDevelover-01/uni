import math
import re

import streamlit as st

st.set_page_config(page_title="مرتب‌سازی درجی", page_icon="🔢", layout="centered")

# راست‌چین کردن صفحه (اعداد و جدول‌ها چپ‌به‌راست می‌مانند)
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

# ---------------------------------------------------------------- الگوریتم
def insertion_sort(values):
    """مرتب‌سازی درجی؛ نتیجه و جزئیات هر مرحله را برمی‌گرداند."""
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
                "بخش باقی‌مانده": str(a[i + 1 :]),
            }
        )
    return a, steps


# ---------------------------------------------------------------- کمکی‌ها
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫−", "01234567890123456789.-")


def parse_numbers(text):
    """رشته را به عدد تبدیل می‌کند (ارقام فارسی و جداکننده‌های , ، ; فاصله پذیرفته می‌شود)."""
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


# ---------------------------------------------------------------- وضعیت
if "numbers" not in st.session_state:
    st.session_state.numbers = []
if "steps" not in st.session_state:
    st.session_state.steps = None  # None یعنی هنوز مرتب نشده


# ---------------------------------------------------------------- رابط
st.title("🔢 مرتب‌سازی درجی")
st.caption("عدد (یا چند عدد با فاصله/ویرگول) وارد کنید، سپس روی «مرتب‌سازی» بزنید.")

with st.form("add_form", clear_on_submit=True):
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
        st.session_state.steps = None 

c1, c2 = st.columns(2)
sort_clicked = c1.button("🔢 مرتب‌سازی درجی", use_container_width=True, type="primary")
clear_clicked = c2.button("🗑 پاک کردن", use_container_width=True)

if clear_clicked:
    st.session_state.numbers = []
    st.session_state.steps = None
    st.rerun()

if sort_clicked:
    if not st.session_state.numbers:
        st.warning("ابتدا چند عدد وارد کنید.")
    else:
        result, steps = insertion_sort(st.session_state.numbers)
        st.session_state.numbers = result
        st.session_state.steps = steps

st.subheader("لیست اعداد")
if st.session_state.numbers:
    st.code(str(st.session_state.numbers), language="python")
    if st.session_state.steps is not None:
        st.success("✅ لیست مرتب شد.")
else:
    st.info("هنوز عددی وارد نشده است.")

if st.session_state.steps:
    with st.expander("مراحل مرتب‌سازی", expanded=True):
        st.table(st.session_state.steps)
elif st.session_state.steps == []:
    st.caption("لیست یک عضو دارد و نیازی به مرتب‌سازی نبود.")
