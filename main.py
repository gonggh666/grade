# 导入工具：csv 用来写表格文件，os 用来判断文件存不存在
import csv
import os





# 补空格到指定宽度：中文算 2 格，英文数字算 1 格，这样列能对齐
def pad(s, n):
    
    w = 0
    for c in s:
        if "\u4e00" <= c <= "\u9fff":
            w = w + 2
        else:
            w = w + 1
    return s + " " * (n - w)

# 按固定宽度打印一行（少几项就补几个空，避免某些行字段不全时报错）
def show_row(row):
    while len(row) < 8:
        row = row + [""]
    print(pad(row[0],12) + pad(row[1],10) + pad(row[2],10) + pad(row[3],18)
          + pad(row[4],10) + pad(row[5],8) + pad(row[6],14) + pad(row[7],6))

# 读一个指定范围内的整数：文字或超范围都提示"输入无效，请重试"，直到输对
def read_number(prompt, low, high):
    while True:
        s = input(prompt)
        try:
            n = int(s)               # 输入文字会报错，跳到 except
            if low <= n <= high:     # 超出范围也不通过
                return str(n)        # 返回规范化的数字字符串，方便比较和写 CSV
        except ValueError:
            pass
        print("输入无效，请重试")

# 成绩换算成绩点的小工具，规则来自 绩点计算表.docx
# 放到文件顶部：只定义一次，不用每轮循环都重新定义
def to_point(gtype, grade):
    # 百分制：按分数段给绩点，60 分以下为 0
    if gtype == "百分制":
        s = float(grade)
        if s >= 90: return 4.0
        if s >= 85: return 3.7
        if s >= 82: return 3.3
        if s >= 78: return 3.0
        if s >= 75: return 2.7
        if s >= 71: return 2.3
        if s >= 66: return 2.0
        if s >= 62: return 1.7
        if s >= 60: return 1.3
        return 0
    # 十级制：用表格查。P（通过）规则是"不计算绩点"，返回 None 表示跳过
    if gtype == "十级制":
        return {"A+":4.0, "A":4.0, "A-":3.7, "B+":3.3, "B":3.0, "B-":2.7,
                "C+":2.3, "C":2.0, "C-":1.7, "D":1.3, "D-":1.0, "F":0, "P":None}.get(grade)
    # 五级制：同样用表格查
    if gtype == "五级制":
        return {"A":4.0, "B":3.0, "C":2.0, "D":1.3, "F":0}.get(grade)
    return None  # 不认识的类型，跳过

# ===== 主循环：做完一个功能就回到菜单，直到选 5 才退出 =====
while True:
    # 每轮之间空一行，看着清楚
    print()

    # 打印标题
    print("=== 成绩绩点计算 ===")

    # 打印五个选项
    print("1. 成绩输入   2. 成绩查询   3. 成绩删除  4. 绩点计算  5. 退出")

    # 停下来等用户输入；只接受 1~5 的数字，输错会一直重问
    choice = read_number("请输入选项：", 1, 5)

    # 选 5：打印告别语，break 跳出循环，程序结束
    if choice == "5":
        print("已退出，再见")
        break

    # 暂时只显示用户选了什么
    print("你选了：" + choice)

    # ===== 以下为"成绩输入"功能，选 1 时触发 =====
    if choice == "1":
        # 依次问 8 项，把每次输入分别存进对应的盒子
        studentID = input("学号：")
        name = input("姓名：")
        semester = input("学期：")
        coursename = input("课程名称：")
        gradetype = input("成绩类别(百分制/十级制/五级制)：")

        # 百分制必须是 0~100 的数字；其他类别（十级制/五级制）照常输入文字等级
        if gradetype == "百分制":
            grade = read_number("成绩：", 0, 100)
        else:
            grade = input("成绩：")

        note = input("备注：")
        credit = input("学分：")  # 第 8 项：学分，绩点加权要用

        # 文件不存在才写表头，存在就跳过（避免每次都重复写表头）
        if not os.path.exists("score.csv"):
            with open("score.csv", "w", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerow(
                    ["studentID", "name", "Semester", "coursename", "gradetype", "grade", "note", "credit"])

        # 以"追加"模式打开，把 8 项作为一行写到文件末尾
        with open("score.csv", "a", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerow(
                [studentID, name, semester, coursename, gradetype, grade, note, credit])

        print("已记录")

    # ===== 以下为"成绩查询"功能，选 2 时触发 =====
    if choice == "2":
        # 文件都不存在，肯定没有记录
        if not os.path.exists("score.csv"):
            print("还没有记录，先输入成绩吧")
        else:
            # 打开文件，把每一行都读出来，rows 是一个装行的列表
            with open("score.csv", "r", newline="", encoding="utf-8-sig") as f:
                rows = list(csv.reader(f))

            # rows[0] 是表头，真正的记录从 rows[1] 开始
            if len(rows) <= 1:
                print("还没有记录，先输入成绩吧")
            else:
                # 先打印一行中文表头，再逐行打印每条记录
                show_row(["学号", "姓名", "学期", "课程名称", "成绩类别", "成绩", "备注", "学分"])
                for row in rows[1:]:
                    show_row(row)

    # ===== 以下为"成绩删除"功能，选 3 时触发 =====
    if choice == "3":
        # 文件都不存在，肯定没有记录
        if not os.path.exists("score.csv"):
            print("还没有记录，先输入成绩吧")
        else:
            with open("score.csv", "r", newline="", encoding="utf-8-sig") as f:
                rows = list(csv.reader(f))
            # 只有表头，没有可删的记录
            if len(rows) <= 1:
                print("还没有记录，先输入成绩吧")
            else:
                # 先列出所有记录，前面加序号（enumerate 自动从 1 开始编号）
                show_row(["序号", "学号", "姓名", "学期", "课程名称", "成绩类别", "成绩", "备注"])
                for i, row in enumerate(rows[1:], start=1):
                    print(f"{i:<12}", end="")  # 打印序号，占 12 格对齐，不换行
                    show_row(row)

                # 下界改成 0：输 0 表示放弃删除，直接回到菜单
                num = int(read_number("请输入要删除的序号（0=取消）：", 0, len(rows) - 1))
                if num == 0:
                    print("已取消删除")
                    continue
                del rows[num]  # rows[0] 是表头，所以第 num 条记录正好在 rows[num]

                # 用 "w" 模式把剩下的行整份写回文件（覆盖原文件，就是"重写 csv"）
                with open("score.csv", "w", newline="", encoding="utf-8-sig") as f:
                    csv.writer(f).writerows(rows)
                print("已删除")

    # ===== 以下为"绩点计算"功能，选 4 时触发 =====
    if choice == "4":
        # 没文件、或只有表头，就没东西可算
        if not os.path.exists("score.csv"):
            print("还没有记录，先输入成绩吧")
        else:
            with open("score.csv", "r", newline="", encoding="utf-8-sig") as f:
                rows = list(csv.reader(f))
            if len(rows) <= 1:
                print("还没有记录，先输入成绩吧")
            else:
                # 按学号分组：groups[学号] = {姓名, 加权绩点和, 学分和, 门数}
                groups = {}
                for row in rows[1:]:
                    while len(row) < 8:
                        row = row + [""]
                    sid, name, sem, course, gtype, grade, note, credit = row
                    p = to_point(gtype, grade)
                    if p is None:      # 比如 P，不计算绩点，直接跳过这门
                        continue
                    # 旧数据没有学分列时，按 1 学分兜底，避免程序报错
                    try:
                        c = float(credit) if credit != "" else 1.0
                    except ValueError:
                        c = 1.0
                    if sid not in groups:  # 第一次遇到这个学号，先建一个空盒子
                        groups[sid] = {"name": name, "weight": 0, "credits": 0, "count": 0}
                    groups[sid]["weight"] += p * c   # 学校公式：绩点 × 学分
                    groups[sid]["credits"] += c      # 学分累加，做分母
                    groups[sid]["count"] += 1

                # 平均学分绩点 = ∑(绩点×学分) ÷ ∑学分
                result = []
                for sid, info in groups.items():
                    avg = info["weight"] / info["credits"]
                    result.append((info["weight"], sid, info["name"], info["count"], avg))

                # 按加权绩点和从高到低排序（元组第一个元素）
                result.sort(reverse=True)

                # 一行行打印，:.1f 表示保留 1 位小数
                total_all = 0
                for weight, sid, name, count, avg in result:
                    print(f"{sid} {name}  共{count}门课程  总绩点 {weight:.1f}  平均绩点 {avg:.1f}")
                    total_all += weight

                # 最后一行：合计绩点（所有人加权绩点相加）
                print(f"合计绩点：{total_all:.1f}")
