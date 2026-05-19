import json
import os
import webbrowser

from generator import DAYS, MEALS

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")

# ANSI colors
C_RESET = "\033[0m"
C_GREEN = "\033[42m\033[30m"
C_BLUE = "\033[44m\033[37m"
C_ORANGE = "\033[43m\033[30m"
C_BOLD = "\033[1m"


def load_json(filename):
    with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as f:
        return json.load(f)


def _get_dish_type(dish_name, fixed_meals, frequent_pool):
    """Determine dish category for coloring."""
    if not dish_name:
        return "empty"
    # Check if it's a fixed meal
    for day_data in fixed_meals.values():
        for meal in MEALS:
            if day_data.get(meal) == dish_name:
                return "fixed"
    if dish_name in frequent_pool:
        return "frequent"
    return "random"


def _color_for(category):
    if category == "fixed":
        return C_GREEN
    elif category == "frequent":
        return C_ORANGE
    return C_BLUE


def print_terminal_table(plan):
    """Print a colored table to the terminal."""
    fixed_meals = load_json("fixed_meals.json")
    frequent_pool = load_json("frequent_pool.json")

    # Header
    print(f"\n{C_BOLD}{'':>6}", end="")
    for meal in MEALS:
        print(f"{meal:　^24}", end="")
    print(C_RESET)

    # Separator
    print("      " + "─" * 24 + " " + "─" * 24)

    for day in DAYS:
        print(f"{C_BOLD}{day:>4}{C_RESET}  ", end="")
        for meal in MEALS:
            dish = plan[day].get(meal)
            if dish:
                category = _get_dish_type(dish, fixed_meals, frequent_pool)
                color = _color_for(category)
                print(f"{color} {dish:　^20} {C_RESET}", end=" ")
            else:
                print(f" {'—':　^20} ", end=" ")
        print()
    print()


def generate_html(plan):
    """Generate HTML file and return the path."""
    fixed_meals = load_json("fixed_meals.json")
    frequent_pool = load_json("frequent_pool.json")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>每周食谱</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
    background: #f5f5f5;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    padding: 20px;
  }
  .container {
    background: white;
    border-radius: 16px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.1);
    overflow: hidden;
    max-width: 700px;
    width: 100%;
  }
  h1 {
    text-align: center;
    padding: 24px;
    background: #2c3e50;
    color: white;
    font-size: 24px;
    letter-spacing: 4px;
  }
  table {
    width: 100%;
    border-collapse: collapse;
  }
  th {
    background: #34495e;
    color: white;
    padding: 14px 16px;
    font-size: 16px;
    letter-spacing: 2px;
  }
  th:first-child { width: 16%; }
  td {
    padding: 12px 16px;
    text-align: center;
    font-size: 16px;
    border-bottom: 1px solid #eee;
  }
  td:first-child {
    font-weight: bold;
    background: #fafafa;
    color: #2c3e50;
    font-size: 17px;
  }
  .fixed { background: #d4efdf; color: #1e7e34; font-weight: bold; }
  .frequent { background: #fdebd0; color: #d35400; font-weight: bold; }
  .random { background: #d6eaf8; color: #2471a3; }
  .empty { color: #bbb; }
  tr:last-child td { border-bottom: none; }
  .legend {
    display: flex;
    justify-content: center;
    gap: 24px;
    padding: 16px;
    font-size: 14px;
    color: #666;
  }
  .legend span {
    display: inline-block;
    width: 16px; height: 16px;
    border-radius: 4px;
    margin-right: 6px;
    vertical-align: text-bottom;
  }
  .legend .l-fixed { background: #d4efdf; border: 1px solid #1e7e34; }
  .legend .l-frequent { background: #fdebd0; border: 1px solid #d35400; }
  .legend .l-random { background: #d6eaf8; border: 1px solid #2471a3; }
  .footer {
    text-align: center;
    padding: 12px;
    color: #999;
    font-size: 12px;
  }
</style>
</head>
<body>
<div class="container">
<h1>📅 每周食谱</h1>
<table>
<tr><th></th><th>午餐</th><th>晚餐</th></tr>
"""

    for day in DAYS:
        html += f"<tr><td>{day}</td>"
        for meal in MEALS:
            dish = plan[day].get(meal)
            if dish:
                category = _get_dish_type(dish, fixed_meals, frequent_pool)
                html += f'<td class="{category}">{dish}</td>'
            else:
                html += '<td class="empty">—</td>'
        html += "</tr>\n"

    html += """</table>
<div class="legend">
  <span class="l-fixed"></span> 固定菜
  <span class="l-frequent"></span> 常吃菜
  <span class="l-random"></span> 随机菜
</div>
<div class="footer">Meal Planner · Generated with ❤</div>
</div>
</body>
</html>"""

    filepath = os.path.join(OUTPUT_DIR, "plan.html")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
    return filepath


def show(plan):
    """Print terminal table and open HTML in browser."""
    print_terminal_table(plan)
    html_path = generate_html(plan)
    webbrowser.open("file:///" + html_path.replace("\\", "/"))
    print(f"  HTML 已保存至: {html_path}")
