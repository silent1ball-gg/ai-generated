#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每周食谱生成器 — CLI 入口"""

import json
import os
from generator import generate_plan, regenerate_meal, load_json, save_json, DAYS, MEALS
from visualizer import show

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    print("=" * 44)
    print("          每周食谱生成器")
    print("=" * 44)


def press_enter():
    input("\n按回车键返回主菜单...")


def menu_main():
    while True:
        clear_screen()
        print_banner()
        print()
        print("  1. 生成本周食谱")
        print("  2. 查看当前计划")
        print("  3. 管理菜品库")
        print("  4. 管理固定菜")
        print("  5. 管理常吃池")
        print("  6. 退出")
        print()
        print("-" * 44)
        choice = input("  请选择 (1-6): ").strip()

        if choice == "1":
            menu_generate()
        elif choice == "2":
            menu_view()
        elif choice == "3":
            menu_dishes()
        elif choice == "4":
            menu_fixed()
        elif choice == "5":
            menu_frequent()
        elif choice == "6":
            print("\n  再见！")
            break
        else:
            print("  无效选择，请重试。")


def menu_generate():
    clear_screen()
    print_banner()
    print()
    print("  正在生成本周食谱...")
    plan = generate_plan()
    show(plan)
    press_enter()


def menu_view():
    while True:
        clear_screen()
        print_banner()
        plan = load_json("plan.json")
        show(plan)
        print()
        print("  1. 换一个菜（重新生成某个餐次）")
        print("  2. 重新生成整周计划")
        print("  3. 返回主菜单")
        print("-" * 44)
        choice = input("  请选择: ").strip()

        if choice == "1":
            menu_reroll_one(plan)
        elif choice == "2":
            plan = generate_plan()
            clear_screen()
            print_banner()
            show(plan)
        elif choice == "3":
            break


def menu_reroll_one(plan):
    clear_screen()
    print_banner()
    print()
    for i, day in enumerate(DAYS):
        lunch = plan[day]["午餐"] or "—"
        dinner = plan[day]["晚餐"] or "—"
        print(f"  {i+1}. {day}  午餐: {lunch}  晚餐: {dinner}")
    print()
    print("  输入格式: <数字> <午/晚>  如: 1 午 表示周一午餐")
    print("  输入 0 返回")
    print("-" * 44)
    choice = input("  ").strip()
    if choice == "0":
        return

    parts = choice.split()
    if len(parts) == 2 and parts[0].isdigit():
        idx = int(parts[0]) - 1
        meal_type = parts[1]
        if 0 <= idx < len(DAYS) and meal_type in ("午", "午餐", "晚", "晚餐"):
            meal = "午餐" if meal_type in ("午", "午餐") else "晚餐"
            plan = regenerate_meal(DAYS[idx], meal)
            clear_screen()
            print_banner()
            print(f"\n  已重新生成 {DAYS[idx]} {meal}")
            show(plan)


# --- Dish management ---

def menu_dishes():
    while True:
        clear_screen()
        print_banner()
        dishes = load_json("dishes.json")
        print(f"\n  当前菜品总数: {len(dishes)}")
        print()
        for i, d in enumerate(dishes, 1):
            tags = ", ".join(d.get("tags", []))
            print(f"  {i:>2}. {d['name']:<10} [{d.get('category', '')}] {tags}")
        print()
        print("  1. 添加菜品")
        print("  2. 删除菜品")
        print("  3. 返回主菜单")
        print("-" * 44)
        choice = input("  请选择: ").strip()

        if choice == "1":
            add_dish()
            menu_dishes_already_done = False
        elif choice == "2":
            idx = input("  输入要删除的编号: ").strip()
            if idx.isdigit() and 1 <= int(idx) <= len(dishes):
                removed = dishes.pop(int(idx) - 1)
                save_json(dishes, "dishes.json")
                print(f"  已删除: {removed['name']}")
                press_enter()
            else:
                print("  无效编号")
                press_enter()
        elif choice == "3":
            break


def add_dish():
    clear_screen()
    print_banner()
    print()
    name = input("  菜品名称: ").strip()
    if not name:
        return
    category = input("  分类 (如: 家常/川菜/西餐): ").strip()
    tags_input = input("  标签，用逗号分隔 (如: 荤,快手): ").strip()
    tags = [t.strip() for t in tags_input.split(",") if t.strip()] if tags_input else []

    dishes = load_json("dishes.json")
    dishes.append({"name": name, "category": category, "tags": tags})
    save_json(dishes, "dishes.json")
    print(f"\n  已添加: {name}")
    press_enter()


# --- Fixed meals management ---

def menu_fixed():
    while True:
        clear_screen()
        print_banner()
        fixed = load_json("fixed_meals.json")
        print()
        header = f"{'':>4}  " + "  ".join(f"{meal:<20}" for meal in MEALS)
        print(header)
        print("  " + "─" * 48)

        for day in DAYS:
            lunch = fixed.get(day, {}).get("午餐") or "—"
            dinner = fixed.get(day, {}).get("晚餐") or "—"
            print(f"  {day}  {lunch:<20}  {dinner:<20}")

        print()
        print("  1. 设置固定菜")
        print("  2. 清除固定菜")
        print("  3. 返回主菜单")
        print("-" * 44)
        choice = input("  请选择: ").strip()

        if choice == "1":
            set_fixed_meal(fixed)
        elif choice == "2":
            clear_fixed_meal(fixed)
        elif choice == "3":
            break


def set_fixed_meal(fixed):
    print()
    for i, day in enumerate(DAYS):
        print(f"  {i+1}. {day}")
    day_idx = input(f"  选择星期 (1-{len(DAYS)}): ").strip()
    if not day_idx.isdigit() or not (1 <= int(day_idx) <= len(DAYS)):
        return
    day = DAYS[int(day_idx) - 1]

    meal = input("  选择餐次 (1=午餐, 2=晚餐): ").strip()
    if meal == "1":
        meal = "午餐"
    elif meal == "2":
        meal = "晚餐"
    else:
        return

    dishes = load_json("dishes.json")
    for i, d in enumerate(dishes):
        print(f"  {i+1}. {d['name']}")
    dish_idx = input("  选择菜品编号: ").strip()
    if not dish_idx.isdigit() or not (1 <= int(dish_idx) <= len(dishes)):
        return
    dish_name = dishes[int(dish_idx) - 1]["name"]

    if day not in fixed:
        fixed[day] = {"午餐": None, "晚餐": None}
    fixed[day][meal] = dish_name
    save_json(fixed, "fixed_meals.json")
    print(f"\n  已设置: {day} {meal} = {dish_name}")
    press_enter()


def clear_fixed_meal(fixed):
    print()
    for i, day in enumerate(DAYS):
        lunch = fixed.get(day, {}).get("午餐") or "—"
        dinner = fixed.get(day, {}).get("晚餐") or "—"
        print(f"  {i+1}. {day}  午: {lunch}  晚: {dinner}")
    idx = input("\n  选择要清除的星期编号 (0 返回): ").strip()
    if idx.isdigit() and 1 <= int(idx) <= len(DAYS):
        day = DAYS[int(idx) - 1]
        fixed[day] = {"午餐": None, "晚餐": None}
        save_json(fixed, "fixed_meals.json")
        print(f"\n  已清除 {day} 的固定菜")
        press_enter()


# --- Frequent pool management ---

def menu_frequent():
    while True:
        clear_screen()
        print_banner()
        frequent = load_json("frequent_pool.json")
        dishes = load_json("dishes.json")
        dish_names = [d["name"] for d in dishes]
        print(f"\n  常吃池 ({len(frequent)} 道):")
        print()
        for i, name in enumerate(frequent, 1):
            in_lib = "*" if name in dish_names else "⚠ (不在菜品库)"
            print(f"  {i:>2}. {name}  {in_lib}")
        print()
        print("  1. 添加菜品到常吃池")
        print("  2. 从常吃池移除")
        print("  3. 返回主菜单")
        print("-" * 44)
        choice = input("  请选择: ").strip()

        if choice == "1":
            # Show dishes not already in frequent pool
            not_in = [d for d in dishes if d["name"] not in frequent]
            if not not_in:
                print("  所有菜品已在常吃池中！")
                press_enter()
                continue
            print()
            for i, d in enumerate(not_in):
                print(f"  {i+1}. {d['name']}")
            idx = input("  选择要加入的菜品编号 (0 返回): ").strip()
            if idx.isdigit() and 1 <= int(idx) <= len(not_in):
                frequent.append(not_in[int(idx) - 1]["name"])
                save_json(frequent, "frequent_pool.json")
                print(f"\n  已加入: {not_in[int(idx) - 1]['name']}")
                press_enter()
        elif choice == "2":
            idx = input("  选择要移除的编号 (0 返回): ").strip()
            if idx.isdigit() and 1 <= int(idx) <= len(frequent):
                name = frequent.pop(int(idx) - 1)
                save_json(frequent, "frequent_pool.json")
                print(f"\n  已移除: {name}")
                press_enter()
            else:
                print("  无效编号")
                press_enter()
        elif choice == "3":
            break


if __name__ == "__main__":
    menu_main()
