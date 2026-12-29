import streamlit as st
from 主程序 import qi_gua_full, get_now_gua
from ai_jiegua import ai_jiegua

import streamlit as st

# ===== 访问口令 =====
ACCESS_CODE = "20071223"   # 改成你自己想要的口令

if st.session_state.get("verified") is not True:
    st.title("🔒 访问验证")
    st.caption("此空间为私人使用，请输入访问口令")
    code = st.text_input("访问口令", type="password")
    if st.button("进入"):
        if code == ACCESS_CODE:
            st.session_state.verified = True
            st.rerun()
        else:
            st.error("口令不正确")
    st.stop()
# ===== 口令验证结束，下面是你原来的代码 =====

# ========== 页面基础设置 ==========
st.set_page_config(page_title="梅花易数 AI 解卦", page_icon="🔮", layout="centered")

st.title("🔮 梅花易数 AI 解卦")
st.caption("请选择起卦方式，输入心中所惑，系统将自动排盘并由 AI 深度解读。")

# ========== 起卦方式选择 ==========
mode = st.radio(
    "请选择起卦方式",
    ["自动读取当前时间起卦", "手动输入农历时间起卦"],
    horizontal=True
)

user_question = st.text_input("🙋 你想问什么事？（例如：今天去爬山天气好吗？）")

# ========== 手动输入时间区域 ==========
lunar_year = lunar_month = lunar_day = shi_name = None

if mode == "手动输入农历时间起卦":
    st.subheader("🗓️ 输入农历时间")

    col1, col2, col3 = st.columns(3)

    with col1:
        lunar_year = st.number_input(
            "农历年份",
            min_value=1,
            max_value=9999,
            value=2026,
            step=1
        )

    with col2:
        lunar_month = st.number_input(
            "农历月份",
            min_value=1,
            max_value=12,
            value=1,
            step=1
        )

    with col3:
        lunar_day = st.number_input(
            "农历日期",
            min_value=1,
            max_value=30,
            value=1,
            step=1
        )

    shi_name = st.selectbox(
        "选择时辰",
        [
            "子时", "丑时", "寅时", "卯时", "辰时", "巳时",
            "午时", "未时", "申时", "酉时", "戌时", "亥时"
        ],
        index=0
    )

# ========== 起卦按钮 ==========
if st.button("✨ 开始起卦并解卦"):
    # 1. 检查问题
    if not user_question.strip():
        st.warning("请先输入你想问的事情，再起卦哦～")
        st.stop()

    # 2. 起卦
    with st.spinner("🔮 正在排盘..."):
        if mode == "自动读取当前时间起卦":
            result, lunar, shi_name_now, now = get_now_gua()

            st.subheader("📜 排盘结果")
            st.caption(
                f"公历 {now.strftime('%Y-%m-%d %H:%M')} ｜ "
                f"农历 {lunar.year}年{lunar.month}月{lunar.day}日 {shi_name_now}"
            )

        else:
            # 手动输入农历时间
            # 这里假设 qi_gua_full 第一个参数是农历年份
            # 如果你实际要的是年支数，需要再转换
            result = qi_gua_full(
                int(lunar_year),
                int(lunar_month),
                int(lunar_day),
                shi_name
            )

            st.subheader("📜 排盘结果")
            st.caption(
                f"农历 {lunar_year}年{lunar_month}月{lunar_day}日 {shi_name}"
            )

    # 3. 显示卦象
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("主卦", result["主卦"])
    col2.metric("互卦", result["互卦"])
    col3.metric("变卦", result["变卦"])
    col4.metric("动爻", result["动爻"])

    # 4. 调用 AI 解卦
    with st.spinner("🤖 AI 正在推演卦象，请稍候..."):
        try:
            ai_answer = ai_jiegua(
                result["主卦"],
                result["互卦"],
                result["变卦"],
                result["动爻"],
                user_question
            )

            st.subheader("🧠 AI 解卦")
            st.markdown(ai_answer)

        except Exception as e:
            st.error(f"❌ 解卦出错：{str(e)}")