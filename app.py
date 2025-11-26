import streamlit as st
import pandas as pd
import os
import datetime

# 1. 网页标题
st.set_page_config(page_title="网吧管家", page_icon="🖥️")  # 让网页标签变好看
st.title('🖥️ 爸爸的网吧智能管家 v2.1')
st.markdown("---")

# === 左侧边栏：输入区域 ===
st.sidebar.header('📝 每日数据录入')
# 默认日期为今天
date = st.sidebar.date_input('📅 选择日期', datetime.date.today())
# 默认营收
income = st.sidebar.number_input('💰 今日总营收 (元)', min_value=0, value=2000)
# 默认上座率
occupancy = st.sidebar.slider('📊 当前上座率 (%)', 0, 100, 70)
st.sidebar.markdown("---")
st.sidebar.header('🥤 商品销量')
item_b = st.sidebar.number_input('红牛/泡面 (物品B) 销量', min_value=0, value=40)

# === 核心大脑：逻辑判断 ===
is_peak = occupancy >= 80
recommend_combo = item_b >= 30
week_day_num = date.weekday()
is_weekend = week_day_num >= 5

# === 核心功能：保存数据 ===
file_path = 'wangba_data.csv'

if st.sidebar.button('📥 点我保存今日数据'):
    new_data = {
        '日期': [date],
        '营收': [income],  # 简化列名，方便画图
        '上座率': [occupancy],
        '物品B销量': [item_b]
    }
    df = pd.DataFrame(new_data)

    try:
        if os.path.exists(file_path):
            df.to_csv(file_path, mode='a', header=False, index=False, encoding='utf-8-sig')
        else:
            df.to_csv(file_path, mode='w', header=True, index=False, encoding='utf-8-sig')
        st.sidebar.success(f'✅ {date} 数据已保存！')
    except PermissionError:
        st.sidebar.error('⚠️ 保存失败！请先关闭正在打开的 Excel 表格！')

# === 右侧主界面 ===

# 1. 经营建议
st.header(f'📊 经营分析 ({date})')
col1, col2 = st.columns(2)

with col1:
    st.subheader("💰 价格建议")
    if is_peak:
        st.error("🔥 **火爆：建议微调涨价**")
    else:
        st.success("✅ **平稳：保持优惠活动**")

with col2:
    st.subheader("🔮 明日预测")
    if is_weekend:
        st.error("🔴 **周末预警：请备货！**")
    else:
        st.success("🟢 **工作日：客流平稳**")

st.markdown("---")

# 2. 历史账本与数据看板 (修复版)
# === 引入画图工具 ===
import matplotlib.pyplot as plt

# 2. 历史账本与图表 (Matplotlib 防弹版)
st.subheader("📊 历史数据看板")

if os.path.exists(file_path):
    # 读取数据
    history_df = pd.read_csv(file_path)

    # --- 1. 先显示那三个大数字 (保留驾驶舱) ---
    total_money = history_df['营收'].sum()
    total_days = len(history_df)
    avg_money = round(total_money / total_days, 1)

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("💰 累计总营收", f"{total_money} 元")
    col_b.metric("📅 经营天数", f"{total_days} 天")
    col_c.metric("📈 平均日营收", f"{avg_money} 元")

    st.markdown("---")

    # --- 2. 再用 Matplotlib 画个折线图 ---
    st.subheader("📈 营收走势 (趋势线)")

    # 创建一个图表
    fig, ax = plt.subplots()
    # 画线：X轴是日期，Y轴是营收，红色(red)，带圆点(marker='o')
    ax.plot(history_df['日期'], history_df['营收'], color='red', marker='o')

    # 设置标题和标签 (用英文防止中文乱码方块)
    ax.set_title('Revenue Trend', fontsize=15)
    ax.set_ylabel('Revenue (RMB)', fontsize=12)
    ax.grid(True)  # 哪怕简单的图，加个网格也显得专业

    # 展示图表
    st.pyplot(fig)

    # --- 3. 底部显示详细表格 ---
    with st.expander("点击查看详细账单表格"):
        st.dataframe(history_df, use_container_width=True)

else:
    st.info("👋 暂无数据，请在左侧录入并保存几天的记录，数据看板就会出现啦！")