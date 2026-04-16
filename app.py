import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# --- 資料庫設定 ---
conn = sqlite3.connect('finance.db', check_same_thread=False)
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS expenses(item TEXT, amount REAL, category TEXT, date TEXT)')
conn.commit()

# --- App 介面 ---
st.set_page_config(page_title="行動記帳本", layout="centered")
st.title("💰 我的記帳 App")

# 1. 側邊欄或頂部輸入
with st.expander("➕ 新增一筆帳目", expanded=True):
    with st.form("add_form", clear_on_submit=True):
        item = st.text_input("消費項目", placeholder="例如：午餐")
        amount = st.number_input("金額", min_value=0.0, step=1.0)
        category = st.selectbox("分類", ["食", "衣", "住", "行", "投資", "娛樂"])
        date = st.date_input("日期", datetime.now())
        submit = st.form_submit_button("儲存紀錄")

        if submit and item:
            c.execute('INSERT INTO expenses VALUES (?,?,?,?)', (item, amount, category, date))
            conn.commit()
            st.success("已成功存檔！")

# 2. 數據分析
st.divider()
st.subheader("📊 本月支出統計")

# 讀取資料
df = pd.read_sql_query('SELECT * FROM expenses', conn)
if not df.empty:
    # 簡單的圓餅圖
    category_sum = df.groupby('category')['amount'].sum().reset_index()
    st.write(f"總計支出：${df['amount'].sum():,.0f}")
    st.bar_chart(data=category_sum, x='category', y='amount')
    
    # 顯示詳細列表
    if st.checkbox("顯示歷史明細"):
        st.dataframe(df.sort_values('date', ascending=False), use_container_width=True)
else:
    st.info("目前還沒有任何紀錄喔！")
    