# 课程分离版：课程信息放 course1.csv，成绩只存 courseID 关联
# 原 main.py 和 score.csv 不动，这里全是新文件

import csv
import os

# ===== 工具函数（沿用原程序的四个）=====

# 补空格到指定宽度：中文算 2 格，英文数字算 1 格
def pad(s, n):
    w = 0
    for c in s:
        if "\u4e00" <= c <= "\u9fff":
            w = w + 2
        else:
            w = w + 1
    return s + " " * (n - w)

# 按给定列宽打印一行
def print_row(cells, widths):
    line = ""
    for i in range(len(cells)):
        line = line + pad(str(cells[i]), widths[i])
    print(line)

# 读一个范围内的整数，输了文字或超范围就重问
def read_number(prompt, low, high):
    while True:
        s = input(prompt)
        try:
            n = int(s)
            if low <= n <= high:
                return str(n)
        except ValueError:
            pass
        print("输入无效，请重试")

# 成绩换算成绩点，规则来自 绩点计算表.docx
def to_point(gtype, grade):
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
    if gtype == "十级制":
        return {"A+":4.0, "A":4.0, "A-":3.7, "B+":3.3, "B":3.0, "B-":2.7,
                "C+":2.3, "C":2.0, "C-":1.7, "D":1.3, "D-":1.0, "F":0, "P":None}.get(grade)
    if gtype == "五级制":
        return {"A":4.0, "B":3.0, "C":2.0, "D":1.3, "F":0}.get(grade)
    return None

# ===== 课程表读写：course1.csv =====

# 把课程表读成字典：courseID -> 该门课的信息
def load_courses():
    courses = {}
    if not os.path.exists("course1.csv"):
        return courses
    with open("course1.csv", "r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    for row in rows[1:]:  # rows[0] 是表头
        while len(row) < 5:
            row = row + [""]
        cid, cname, sem, gtype, credit = row
        courses[cid] = {"coursename": cname, "semester": sem,
                        "gradetype": gtype, "credit": credit}
    return courses

# 把课程字典整份写回 course1.csv
def save_courses(courses):
    with open("course1.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["courseID", "coursename", "Semester", "gradetype", "credit"])
        for cid, info in courses.items():
            w.writerow([cid, info["coursename"], info["semester"],
                        info["gradetype"], info["credit"]])

# ===== 成绩表读写：score1.csv =====

# 成绩表读成列表，每项是 [学号, 姓名, 课程号, 成绩, 备注]
def load_scores():
    if not os.path.exists("score1.csv"):
        return []
    with open("score1.csv", "r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    return rows[1:] if len(rows) > 1 else []  # 去掉表头

# 把成绩整份写回 score1.csv
def save_scores(scores):
    with open("score1.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["studentID", "name", "courseID", "grade", "note"])
        w.writerows(scores)

# ===== 迁移旧数据：只读 score.csv，生成两个新文件 =====

def migrate():
    # 新文件只要有一个已存在，就不重复迁移
    if os.path.exists("course1.csv") or os.path.exists("score1.csv"):
        return
    if not os.path.exists("score.csv"):
        return
    with open("score.csv", "r", newline="", encoding="utf-8-sig") as f:
        old = list(csv.reader(f))

    course_map = {}   # 课程四元组 -> 课程号
    new_scores = []
    for row in old[1:]:
        sid, name, sem, cname, gtype, grade, note, credit = row[:8]
        key = (cname, sem, gtype, credit)  # 四项完全一样才算同一门课
        if key not in course_map:
            course_map[key] = "C%03d" % (len(course_map) + 1)  # 迁移时自动编号 C001、C002...
        new_scores.append([sid, name, course_map[key], grade, note])

    courses = {}
    for key, cid in course_map.items():
        cname, sem, gtype, credit = key
        courses[cid] = {"coursename": cname, "semester": sem,
                        "gradetype": gtype, "credit": credit}
    save_courses(courses)
    save_scores(new_scores)
    print("已迁移：%d 门课程，%d 条成绩" % (len(courses), len(new_scores)))

# 程序启动先试迁移（不动原文件）
migrate()

# ===== 主循环 =====
while True:
    print()
    print("=== 成绩绩点计算（课程分离版）===")
    print("1. 课程输入  2. 课程删除  3. 课程显示  4. 成绩输入")
    print("5. 成绩查询  6. 成绩删除  7. 绩点计算  8. 退出")
    choice = read_number("请输入选项：", 1, 8)

    if choice == "8":
        print("已退出，再见")
        break

    print("你选了：" + choice)
    courses = load_courses()   # 每轮重新读文件，保证拿到最新数据
    scores = load_scores()
    SW = [12, 10, 10, 18, 10, 8, 14]   # 成绩表列宽
    CW = [10, 20, 10, 12, 8]           # 课程表列宽

    # ===== 选 1：课程输入（课程号手动输入）=====
    if choice == "1":
        cid = input("课程号：")
        if cid in courses:
            print("这个课程号已存在，请换一个")
            continue
        cname = input("课程名称：")
        sem = input("学期：")
        gtype = input("成绩类别(百分制/十级制/五级制)：")
        credit = input("学分：")
        courses[cid] = {"coursename": cname, "semester": sem,
                        "gradetype": gtype, "credit": credit}
        save_courses(courses)
        print("课程已记录")

    # ===== 选 2：课程删除（连同相关成绩一起删）=====
    if choice == "2":
        if not courses:
            print("还没有课程，先选 1 添加课程吧")
        else:
            items = list(courses.items())  # 固定顺序，方便按序号选
            for i, (cid, info) in enumerate(items, start=1):
                print(f"{i:<6}", end="")
                print_row([cid, info["coursename"], info["semester"],
                           info["gradetype"], info["credit"]], CW)
            # 下界改成 0：输 0 表示放弃删除，直接回到菜单
            num = int(read_number("请输入要删除的序号（0=取消）：", 0, len(items)))
            if num == 0:
                print("已取消删除")
                continue
            cid = items[num - 1][0]  # 取出要删的课程号

            left = []                # 保留下来的成绩
            removed = 0
            for row in scores:
                if row[2] == cid:    # 第 3 项是课程号，对上就删
                    removed += 1
                else:
                    left.append(row)
            del courses[cid]
            save_courses(courses)
            save_scores(left)
            print("课程已删除，同时删除了 %d 条相关成绩" % removed)

    # ===== 选 3：课程显示 =====
    if choice == "3":
        if not courses:
            print("还没有课程，先选 1 添加课程吧")
        else:
            print_row(["课程号", "课程名称", "学期", "类别", "学分"], CW)
            for cid, info in courses.items():
                print_row([cid, info["coursename"], info["semester"],
                           info["gradetype"], info["credit"]], CW)

    # ===== 选 4：成绩输入 =====
    if choice == "4":
        sid = input("学号：")
        name = input("姓名：")
        cid = input("课程号：")
        if cid not in courses:
            print("课程号不存在，请先选 1 添加课程")
            continue
        # 成绩格式由课程的类别决定
        if courses[cid]["gradetype"] == "百分制":
            grade = read_number("成绩：", 0, 100)
        else:
            grade = input("成绩（等级）：")
        note = input("备注：")
        scores.append([sid, name, cid, grade, note])
        save_scores(scores)
        print("已记录")

    # ===== 选 5：成绩查询（把课程号翻译成课程名）=====
    if choice == "5":
        if not scores:
            print("还没有记录，先输入成绩吧")
        else:
            print_row(["学号", "姓名", "课程号", "课程名称", "类别", "成绩", "备注"], SW)
            for row in scores:
                sid, name, cid, grade, note = row
                info = courses.get(cid)  # 用课程号去课程表查详情
                cname = info["coursename"] if info else "未知课程"
                gtype = info["gradetype"] if info else "?"
                print_row([sid, name, cid, cname, gtype, grade, note], SW)

    # ===== 选 6：成绩删除 =====
    if choice == "6":
        if not scores:
            print("还没有记录，先输入成绩吧")
        else:
            for i, row in enumerate(scores, start=1):
                print(f"{i:<6}", end="")
                print_row(row, SW)
            # 下界改成 0：输 0 表示放弃删除，直接回到菜单
            num = int(read_number("请输入要删除的序号（0=取消）：", 0, len(scores)))
            if num == 0:
                print("已取消删除")
                continue
            del scores[num - 1]  # 新成绩表没有表头，第 num 条就在 num-1
            save_scores(scores)
            print("已删除")

    # ===== 选 7：绩点计算（学分和类别都从课程表取）=====
    if choice == "7":
        if not scores:
            print("还没有记录，先输入成绩吧")
        else:
            groups = {}
            for row in scores:
                sid, name, cid, grade, note = row
                info = courses.get(cid)
                if info is None:      # 找不到课程就跳过这门
                    continue
                p = to_point(info["gradetype"], grade)
                if p is None:         # P（通过）不算绩点
                    continue
                try:
                    c = float(info["credit"]) if info["credit"] != "" else 1.0
                except ValueError:
                    c = 1.0
                if sid not in groups:
                    groups[sid] = {"name": name, "weight": 0, "credits": 0, "count": 0}
                groups[sid]["weight"] += p * c
                groups[sid]["credits"] += c
                groups[sid]["count"] += 1

            result = []
            for sid, info in groups.items():
                avg = info["weight"] / info["credits"]
                result.append((info["weight"], sid, info["name"], info["count"], avg))
            result.sort(reverse=True)

            total_all = 0
            for weight, sid, name, count, avg in result:
                print(f"{sid} {name}  共{count}门课程  总绩点 {weight:.1f}  平均绩点 {avg:.1f}")
                total_all += weight
            print(f"合计绩点：{total_all:.1f}")
