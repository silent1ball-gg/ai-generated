import json
import random
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
MEALS = ["午餐", "晚餐"]


def load_json(filename):
    with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data, filename):
    with open(os.path.join(DATA_DIR, filename), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_plan():
    dishes = load_json("dishes.json")
    fixed_meals = load_json("fixed_meals.json")
    frequent_pool = load_json("frequent_pool.json")

    dish_names = [d["name"] for d in dishes]

    # Build dish info lookup
    dish_info_map = {d["name"]: d for d in dishes}

    def get_max_use(name):
        info = dish_info_map.get(name)
        if info and "max_per_week" in info:
            return info["max_per_week"]
        if name in frequent_pool:
            return 3
        return 2

    plan = {day: {"午餐": None, "晚餐": None} for day in DAYS}

    # Step 1: Fill fixed meals
    for day in DAYS:
        if day in fixed_meals:
            for meal in MEALS:
                dish = fixed_meals[day].get(meal)
                if dish and dish in dish_names:
                    plan[day][meal] = dish

    # Step 2: Fill remaining slots
    for day in DAYS:
        for meal in MEALS:
            if plan[day][meal] is not None:
                continue
            pool = _build_pool(day, meal, plan, dish_names, get_max_use)
            if pool:
                plan[day][meal] = random.choice(pool)
            # else: leave empty — user needs to add more dishes

    save_json(plan, "plan.json")
    return plan


def _build_pool(day, meal, plan, dish_names, get_max_use):
    day_idx = DAYS.index(day)
    paired_dish = plan[day]["午餐"] if meal == "晚餐" else plan[day]["晚餐"]

    # Count current usage
    usage = {}
    last_used = {}
    for d in DAYS:
        for m in MEALS:
            dish = plan[d].get(m)
            if dish:
                usage[dish] = usage.get(dish, 0) + 1
                last_used[dish] = d

    pool = []
    for name in dish_names:
        # Same day no repeat
        if paired_dish == name:
            continue
        # Consecutive days no repeat
        prev_day = DAYS[day_idx - 1] if day_idx > 0 else None
        next_day = DAYS[day_idx + 1] if day_idx < len(DAYS) - 1 else None
        if prev_day and last_used.get(name) == prev_day:
            continue
        if next_day and last_used.get(name) == next_day:
            continue
        # max_per_week — hard constraint, no fallback
        max_use = get_max_use(name)
        if usage.get(name, 0) >= max_use:
            continue
        pool.append(name)

    return pool


def regenerate_meal(day, meal):
    """Manually regenerate a single meal slot."""
    plan = load_json("plan.json")
    dishes = load_json("dishes.json")
    frequent_pool = load_json("frequent_pool.json")

    dish_names = [d["name"] for d in dishes]
    dish_info_map = {d["name"]: d for d in dishes}

    def get_max_use(name):
        info = dish_info_map.get(name)
        if info and "max_per_week" in info:
            return info["max_per_week"]
        if name in frequent_pool:
            return 3
        return 2

    # Clear the target slot
    plan[day][meal] = None

    pool = _build_pool(day, meal, plan, dish_names, get_max_use)
    if pool:
        plan[day][meal] = random.choice(pool)
    else:
        plan[day][meal] = None

    save_json(plan, "plan.json")
    return plan
