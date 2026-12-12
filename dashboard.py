import pandas as pd
import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Traffic Dashboard", layout="wide")
st.title("Giám sát giao thông")

try:
    total = requests.get(f"{API}/stats/total", timeout=3).json()
    timeline = pd.DataFrame(requests.get(f"{API}/stats/timeline", timeout=3).json())
except requests.exceptions.RequestException:
    st.error("Không kết nối được API. Hãy kiểm tra uvicorn đã chạy chưa.")
    st.stop()

if not total:
    st.info("Chưa có dữ liệu. Hãy chạy counter.py và đi qua vạch.")
    st.stop()

st.subheader("Tổng số đã đếm")
cols = st.columns(len(total))
for col, (name, count) in zip(cols, total.items()):
    col.metric(name, count)

st.subheader("Theo thời gian (mỗi phút)")
chart = timeline.pivot_table(index="minute", columns="vehicle",
                             values="count", aggfunc="sum").fillna(0)
st.bar_chart(chart)

if st.button("Làm mới"):
    st.rerun()
