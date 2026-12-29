from ai_jiegua import ai_jiegua

from typing import Union, Tuple
from datetime import datetime

# ===================== 基础卦象数据 =====================
# 先天八卦数：1乾 2兑 3离 4震 5巽 6坎 7艮 8坤
# yaos: 从下到上的三爻，1=阳爻，0=阴爻
BA_GUA = {
    1: {"name": "乾", "symbol": "天", "yaos": [1, 1, 1]},
    2: {"name": "兑", "symbol": "泽", "yaos": [1, 1, 0]},
    3: {"name": "离", "symbol": "火", "yaos": [1, 0, 1]},
    4: {"name": "震", "symbol": "雷", "yaos": [1, 0, 0]},
    5: {"name": "巽", "symbol": "风", "yaos": [0, 1, 1]},
    6: {"name": "坎", "symbol": "水", "yaos": [0, 1, 0]},
    7: {"name": "艮", "symbol": "山", "yaos": [0, 0, 1]},
    8: {"name": "坤", "symbol": "地", "yaos": [0, 0, 0]},
}

# 六十四卦卦名表：[上卦数字][下卦数字] = 卦名
LIU_SHI_SI_GUA = {
    1: {1: "乾为天", 2: "泽天夬", 3: "火天大有", 4: "雷天大壮", 5: "风天小畜", 6: "水天需", 7: "山天大畜", 8: "地天泰"},
    2: {1: "天泽履", 2: "兑为泽", 3: "火泽睽", 4: "雷泽归妹", 5: "风泽中孚", 6: "水泽节", 7: "山泽损", 8: "地泽临"},
    3: {1: "天火同人", 2: "泽火革", 3: "离为火", 4: "雷火丰", 5: "风火家人", 6: "水火既济", 7: "山火贲", 8: "地火明夷"},
    4: {1: "天雷无妄", 2: "泽雷随", 3: "火雷噬嗑", 4: "震为雷", 5: "风雷益", 6: "水雷屯", 7: "山雷颐", 8: "地雷复"},
    5: {1: "天风姤", 2: "泽风大过", 3: "火风鼎", 4: "雷风恒", 5: "巽为风", 6: "水风井", 7: "山风蛊", 8: "地风升"},
    6: {1: "天水讼", 2: "泽水困", 3: "火水未济", 4: "雷水解", 5: "风水涣", 6: "坎为水", 7: "山水蒙", 8: "地水师"},
    7: {1: "天山遁", 2: "泽山咸", 3: "火山旅", 4: "雷山小过", 5: "风山渐", 6: "水山蹇", 7: "艮为山", 8: "地山谦"},
    8: {1: "天地否", 2: "泽地萃", 3: "火地晋", 4: "雷地豫", 5: "风地观", 6: "水地比", 7: "山地剥", 8: "坤为地"},
}

# 十二时辰对应地支数：子1 丑2 ... 亥12
SHI_CHEN_ZHI_NUM = {
    "子时": 1, "丑时": 2, "寅时": 3, "卯时": 4,
    "辰时": 5, "巳时": 6, "午时": 7, "未时": 8,
    "申时": 9, "酉时": 10, "戌时": 11, "亥时": 12
}

# 十二时辰对照表（原有功能保留）
SHI_CHEN_DATA = [
    {"name": "子时", "alias": "子", "start_hour": 23, "end_hour": 0},
    {"name": "丑时", "alias": "丑", "start_hour": 1, "end_hour": 2},
    {"name": "寅时", "alias": "寅", "start_hour": 3, "end_hour": 4},
    {"name": "卯时", "alias": "卯", "start_hour": 5, "end_hour": 6},
    {"name": "辰时", "alias": "辰", "start_hour": 7, "end_hour": 8},
    {"name": "巳时", "alias": "巳", "start_hour": 9, "end_hour": 10},
    {"name": "午时", "alias": "午", "start_hour": 11, "end_hour": 12},
    {"name": "未时", "alias": "未", "start_hour": 13, "end_hour": 14},
    {"name": "申时", "alias": "申", "start_hour": 15, "end_hour": 16},
    {"name": "酉时", "alias": "酉", "start_hour": 17, "end_hour": 18},
    {"name": "戌时", "alias": "戌", "start_hour": 19, "end_hour": 20},
    {"name": "亥时", "alias": "亥", "start_hour": 21, "end_hour": 22},
]


# ===================== 原有时辰转换函数 =====================
def shi_chen_to_time(input_str: str) -> Union[str, None]:
    input_clean = input_str.strip()
    for item in SHI_CHEN_DATA:
        if input_clean in (item["name"], item["alias"]):
            start, end = item["start_hour"], item["end_hour"]
            return f"{start:02d}:00～{end:02d}:59"
    return None


def time_to_shi_chen(input_str: str) -> Union[str, None]:
    import re
    input_clean = input_str.strip()
    time_pattern = r'^(\d{1,2})(?:[:：点时](\d{0,2})(?:分|半)?)?$'
    match_result = re.match(time_pattern, input_clean)
    if not match_result:
        return None

    try:
        hour = int(match_result.group(1))
        minute_part = match_result.group(2)
        minute = 0 if not minute_part else (30 if minute_part == "半" else int(minute_part))
    except ValueError:
        return None

    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        return None

    if hour == 23 or hour == 0:
        return "子时"
    for item in SHI_CHEN_DATA[1:]:
        if item["start_hour"] <= hour <= item["end_hour"]:
            return item["name"]
    return None


# ===================== 梅花易数起卦核心函数 =====================
def get_gua_by_num(num: int) -> dict:
    """根据八卦数字返回卦信息"""
    return BA_GUA.get(num, {})


def get_gua_name(upper_num: int, lower_num: int) -> str:
    """根据上下卦数字返回六十四卦全名"""
    return LIU_SHI_SI_GUA.get(upper_num, {}).get(lower_num, "未知卦")


def cal_main_gua(year_num: int, month: int, day: int, shi_num: int) -> Tuple[int, int, int]:
    """
    计算主卦上下卦 + 动爻
    返回：(上卦数字, 下卦数字, 动爻位置1-6)
    """
    sum_ymd = year_num + month + day
    sum_all = sum_ymd + shi_num

    # 上卦：年+月+日 除以8取余，余0为8
    upper_remain = sum_ymd % 8
    upper_num = upper_remain if upper_remain != 0 else 8

    # 下卦：年+月+日+时 除以8取余，余0为8
    lower_remain = sum_all % 8
    lower_num = lower_remain if lower_remain != 0 else 8

    # 动爻：总和除以6取余，余0为6爻动
    move_remain = sum_all % 6
    move_line = move_remain if move_remain != 0 else 6

    return upper_num, lower_num, move_line


def get_six_yaos(upper_num: int, lower_num: int) -> list:
    """把上下卦合成六爻列表（索引0=初爻最下，索引5=上爻最上）"""
    lower_yaos = get_gua_by_num(lower_num)["yaos"]
    upper_yaos = get_gua_by_num(upper_num)["yaos"]
    return lower_yaos + upper_yaos


def cal_mutual_gua(six_yaos: list) -> Tuple[int, int]:
    """
    计算互卦：上互取3、4、5爻，下互取2、3、4爻（从下往上数）
    返回：(互卦上卦数字, 互卦下卦数字)
    """
    # 索引：0初爻 1二爻 2三爻 3四爻 4五爻 5上爻
    lower_mutual_yaos = [six_yaos[1], six_yaos[2], six_yaos[3]]  # 二、三、四爻
    upper_mutual_yaos = [six_yaos[2], six_yaos[3], six_yaos[4]]  # 三、四、五爻

    # 反向查表：根据三爻找对应卦数字
    def find_gua_num(yaos):
        for num, info in BA_GUA.items():
            if info["yaos"] == yaos:
                return num
        return 0

    return find_gua_num(upper_mutual_yaos), find_gua_num(lower_mutual_yaos)


def cal_changed_gua(six_yaos: list, move_line: int) -> Tuple[int, int]:
    """
    计算变卦：动爻阴阳反转，再拆分上下卦
    返回：(变卦上卦数字, 变卦下卦数字)
    """
    yaos_copy = six_yaos.copy()
    idx = move_line - 1  # 动爻1对应索引0
    yaos_copy[idx] = 1 - yaos_copy[idx]  # 0变1，1变0

    lower_yaos = yaos_copy[:3]
    upper_yaos = yaos_copy[3:]

    def find_gua_num(yaos):
        for num, info in BA_GUA.items():
            if info["yaos"] == yaos:
                return num
        return 0

    return find_gua_num(upper_yaos), find_gua_num(lower_yaos)


def qi_gua_full(year_num: int, month: int, day: int, shi_name: str) -> dict:
    """完整起卦流程，返回格式化结果"""
    shi_num = SHI_CHEN_ZHI_NUM.get(shi_name, 0)
    if shi_num == 0:
        return "时辰输入错误"

    upper_main, lower_main, move_line = cal_main_gua(year_num, month, day, shi_num)
    main_name = get_gua_name(lower_main, upper_main)

    six_yaos = get_six_yaos(upper_main, lower_main)

    upper_mutual, lower_mutual = cal_mutual_gua(six_yaos)
    mutual_name = get_gua_name(lower_mutual, upper_mutual)

    upper_changed, lower_changed = cal_changed_gua(six_yaos, move_line)
    changed_name = get_gua_name(lower_changed, upper_changed)

    return {
        "主卦": main_name,       # 主卦名，比如 "风水涣"
        "互卦": mutual_name,      # 互卦名
        "变卦": changed_name,   # 变卦名
        "动爻": move_line       # 动爻，1~6
    }

# ===================== 主交互程序 =====================
def main():
    print("===== 梅花易数 · 年月日时起卦工具 =====")
    print("1 → 手动输入农历时间起卦")
    print("2 → 自动读取当前时间起卦（需安装lunardate库）")
    print("3 → 时辰-时间互转工具（原有功能）")
    print("q → 退出程序\n")

    choice = input("请选择功能：").strip().lower()

    if choice == "1":
        print("\n--- 手动输入农历参数 ---")
        try:
            year_num = int(input("请输入年地支数（如午年=7）："))
            month = int(input("请输入农历月份（如10）："))
            day = int(input("请输入农历日期（如28）："))
            shi_input = input("请输入时辰（如 午时/午）：").strip()

            # 兼容单字时辰
            if len(shi_input) == 1:
                shi_name = shi_input + "时"
            else:
                shi_name = shi_input

            result = qi_gua_full(year_num, month, day, shi_name)
            print("\n" + "=" * 30)
            # 1. 打印给用户看（中文标签）
            print(f"主卦：{result['主卦']}，{result['动爻']}爻动")
            print(f"互卦：{result['互卦']}")
            print(f"变卦：{result['变卦']}，{result['动爻']}爻动")

            # 2. 传递给 AI 大师（中文标签）
            ai_result = ai_jiegua(result["主卦"], result["互卦"], result["变卦"], result["动爻"])
            print("【AI解卦结果】：\n", ai_result)
        except ValueError:
            print("❌ 输入数字不合法\n")

    elif choice == "2":
        try:
            from lunardate import LunarDate
        except ImportError:
            print("\n❌ 未安装农历库，请先执行：pip install lunardate")
            print("或者使用【模式1】手动输入农历时间\n")
            return

        now = datetime.now()
        lunar = LunarDate.from_solar_date(now.year, now.month, now.day)        # 计算年地支数：2026是丙午年，午=7
        # 地支循环：子丑寅卯辰巳午未申酉戌亥，年支 = (年份-4) % 12 + 1
        year_zhi_num = (lunar.year - 4) % 12 + 1

        # 计算当前时辰
        hour = now.hour
        if hour == 23 or hour == 0:
            shi_name = "子时"
        else:
            shi_name = time_to_shi_chen(str(hour))

        result = qi_gua_full(year_zhi_num, lunar.month, lunar.day, shi_name)
        print("\n" + "="*30)
        print(f"当前公历：{now.strftime('%Y-%m-%d %H:%M')}")
        print(f"当前农历：{lunar.year}年{lunar.month}月{lunar.day}日 {shi_name}")
        print(f"年支数：{year_zhi_num}，时辰数：{SHI_CHEN_ZHI_NUM[shi_name]}")
        print("-"*30)
        print(result)
        print("="*30 + "\n")
        # 1. 先让用户输入问题，并去掉首尾多余的空格
        user_question = input("\n🙋 请输入你这次起卦想问的具体事情（例如：今天去爬山天气好吗？）：").strip()

        # 2. 把用户的问题，作为第5个参数传给 AI
        print("\n🤖 AI正在结合你的问题解卦，请稍候...\n")
        ai_result = ai_jiegua(result["主卦"], result["互卦"], result["变卦"], result["动爻"], user_question)
        print("【AI解卦结果】：\n", ai_result)

    elif choice == "3":
        print("\n▪ 输入时辰（如 子时/子），输出对应时间区间")
        print("▪ 输入时间（如 23:00/12点/0点半），输出对应时辰")
        print("▪ 输入 q 退出该模式\n")
        while True:
            user_input = input("请输入内容：")
            if user_input.strip().lower() in ("q", "quit", "退出"):
                print("退出时辰转换模式\n")
                break
            time_res = shi_chen_to_time(user_input)
            if time_res:
                print(f"✅ 对应时间区间：{time_res}\n")
                continue
            shi_res = time_to_shi_chen(user_input)
            if shi_res:
                print(f"✅ 对应时辰：{shi_res}\n")
                continue
            print("❌ 输入不合法\n")

    elif choice in ("q", "quit", "退出"):
        print("程序已退出")
        return
    else:
        print("❌ 无效选择\n")


def get_now_gua():
    """自动读取当前时间起卦，返回 (result, lunar, shi_name, now)"""
    from lunardate import LunarDate

    now = datetime.now()
    lunar = LunarDate.fromSolarDate(now.year, now.month, now.day)

    # 计算年地支数：子丑寅卯辰巳午未申酉戌亥，年支 = (年份-4) % 12 + 1
    year_zhi_num = (lunar.year - 4) % 12 + 1

    # 计算当前时辰
    hour = now.hour
    if hour == 23 or hour == 0:
        shi_name = "子时"
    else:
        shi_name = time_to_shi_chen(str(hour))

    result = qi_gua_full(year_zhi_num, lunar.month, lunar.day, shi_name)
    return result, lunar, shi_name, now

if __name__ == "__main__":
    main()
