
# 每周食谱生成器

一个 Python CLI 程序，帮你决定每周午餐和晚餐吃什么。

## 功能

- **固定菜**：每周特定日期吃特定菜（如每周三晚餐吃饺子）
- **常吃池**：高频出现的菜，生成时有更高概率被选中
- **随机生成**：剩余空位从菜品库随机填充
- **智能约束**：自动避免同日重复、连续天重复、同周多次出现
- **可视化**：终端彩色表格 + HTML 浏览器展示
- **灵活管理**：增删菜品、调整常吃池、单独重选某个餐次

## 运行

```bash
python main.py
```

## 文件结构

```
meal-planner/
├── main.py               # CLI 入口
├── generator.py          # 生成逻辑
├── visualizer.py         # 可视化输出
├── data/
│   ├── dishes.json       # 菜品库
│   ├── fixed_meals.json  # 固定日期菜
│   ├── frequent_pool.json # 常吃池
│   └── plan.json         # 当前计划
└── output/
    └── plan.html         # HTML 可视化
```
