import os
from openai import OpenAI
import streamlit as st

# 1. 初始化客户端（指向火山方舟的地址）
client = OpenAI(
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    api_key = st.secrets["openai"]["api_key"]
)


def ai_jiegua(zhu_gua, hu_gua, bian_gua, dong_yao, question):
    # 2. 构建解卦框架（加入了用户的提问 question）
    jieshuo_kuangjia = f"""
    你是一位精通《梅花易数》的国学大师。

    【求测者提问】：{question}
    【起卦结果】：主卦：{zhu_gua}，互卦：{hu_gua}，变卦：{bian_gua}，动爻：{dong_yao}。

    解读要求：
    1. 必须紧扣【求测者提问】的具体事件进行分析，不要说空话。
    2. 分析体用生克关系。
    3. 结合互卦看过程，变卦看结果。
    4. 语言通俗易懂，给出明确的吉凶判断和行动建议。
    """

    try:
        # 3. 调用模型
        response = client.chat.completions.create(
            model="doubao-seed-evolving",
            messages=[
                {"role": "system", "content": jieshuo_kuangjia},
                {"role": "user", "content": "请结合上述信息开始解卦。"},
            ],
            stream=True  # 开启流式输出，实现打字机效果
        )

        # 准备一个空篮子，用来收集完整的文字
        full_answer = ""

        # 循环接收大模型发来的每一个小数据块（chunk）
        for chunk in response:
            # 安全检查：确保这个数据块里有内容
            if chunk.choices and chunk.choices[0].delta.content:
                # 提取出这一小截文字
                text = chunk.choices[0].delta.content

                # 把文字放进篮子里攒起来
                full_answer += text

                # 核心打印：end="" 表示不换行，flush=True 表示立刻显示在屏幕上
                print(text, end="", flush=True)

        # 全部打印完后，换个行，保持终端界面整洁
        print()

        # 最后把完整的报告返回给主程序
        return full_answer

    except Exception as e:
        return f"调用失败：{str(e)}"


# 4. 这里的代码只有在直接运行这个文件时才会执行（用于单独测试）
if __name__ == "__main__":
    # 假设这是你起卦程序算出来的结果
    zhu = "风水涣"
    hu = "山雷颐"
    bian = "天水讼"
    dong = 4
    test_question = "今天去爬山天气好吗？"

    print("🤖 AI正在解卦，请稍候...\n")
    result = ai_jiegua(zhu, hu, bian, dong, test_question)
    print("【AI解卦结果】：\n", result)