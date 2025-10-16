import tkinter as tk
from tkinter import messagebox

# 保存补仓输入框引用
rebalance_entries = []


def calculate_profit(initial_amount, entry_price, exit_price, leverage, fee_rate, direction):
    """
    initial_amount: 初始资金
    entry_price: 开仓价格
    exit_price: 平仓价格
    leverage: 杠杆倍数
    fee_rate: 手续费率（如0.001表示千分之一）
    direction: 'long' 或 'short'
    """

    # 初始仓位
    total_cost = initial_amount
    total_position = initial_amount * leverage / entry_price

    # 处理补仓
    for amount_entry, price_entry in rebalance_entries:
        if amount_entry.get() and price_entry.get():
            amount = float(amount_entry.get())
            price = float(price_entry.get())
            total_cost += amount
            total_position += amount * leverage / price

    # 多空方向
    gross_profit = 0
    if direction == "long":
        gross_profit += (exit_price - entry_price) * (initial_amount * leverage / entry_price)
        for amount_entry, price_entry in rebalance_entries:
            if amount_entry.get() and price_entry.get():
                amount = float(amount_entry.get())
                price = float(price_entry.get())
                gross_profit += (exit_price - price) * (amount * leverage / price)
    else:  # 空单
        gross_profit += (entry_price - exit_price) * (initial_amount * leverage / entry_price)
        for amount_entry, price_entry in rebalance_entries:
            if amount_entry.get() and price_entry.get():
                amount = float(amount_entry.get())
                price = float(price_entry.get())
                gross_profit += (price - exit_price) * (amount * leverage / price)

    # 手续费（开仓 + 平仓）
    fee = total_cost * leverage * fee_rate * 2

    # 净收益
    net_profit = gross_profit - fee
    roi = (net_profit / total_cost) * 100
    return net_profit, roi


def run_calc():
    try:
        initial_amount = float(entry_entry.get())
        entry_price = float(open_entry.get())
        exit_price = float(close_entry.get())
        leverage = float(leverage_entry.get())
        fee_rate = float(fee_entry.get())
        direction = direction_var.get()

        net_profit, roi = calculate_profit(initial_amount, entry_price, exit_price, leverage, fee_rate, direction)

        if net_profit >= 0:
            messagebox.showinfo("计算结果", f"✅ 收益金额: {net_profit:.2f} USDT\n✅ 收益率: {roi:.2f}%")
        else:
            messagebox.showwarning("计算结果", f"❌ 收益金额: {net_profit:.2f} USDT\n❌ 收益率: {roi:.2f}%")

    except ValueError:
        messagebox.showerror("错误", "请输入正确的数字！")


def create_rebalance_inputs():
    """根据补仓次数生成输入框"""
    global rebalance_entries
    try:
        count = int(rebalance_count_entry.get())
        for widget in frame_rebalance_inputs.winfo_children():
            widget.destroy()
        rebalance_entries.clear()

        for i in range(count):
            tk.Label(frame_rebalance_inputs, text=f"补仓{i + 1} 金额:").grid(row=i, column=0, padx=5, pady=2)
            amount_entry = tk.Entry(frame_rebalance_inputs, width=10)
            amount_entry.grid(row=i, column=1, padx=5, pady=2)

            tk.Label(frame_rebalance_inputs, text=f"价格:").grid(row=i, column=2, padx=5, pady=2)
            price_entry = tk.Entry(frame_rebalance_inputs, width=10)
            price_entry.grid(row=i, column=3, padx=5, pady=2)

            # 绑定输入事件，实时更新成本信息
            amount_entry.bind("<KeyRelease>", lambda e: update_rebalance_info())
            price_entry.bind("<KeyRelease>", lambda e: update_rebalance_info())

            rebalance_entries.append((amount_entry, price_entry))

        update_rebalance_info()

    except ValueError:
        messagebox.showerror("错误", "请输入正确的补仓次数！")


def update_rebalance_info():
    """实时更新补仓后的总金额和成本价"""
    try:
        initial_amount = float(entry_entry.get()) if entry_entry.get() else 0
        entry_price = float(open_entry.get()) if open_entry.get() else 1
        leverage = float(leverage_entry.get()) if leverage_entry.get() else 1

        total_cost = initial_amount
        total_position = initial_amount * leverage / entry_price

        for amount_entry, price_entry in rebalance_entries:
            if amount_entry.get() and price_entry.get():
                amount = float(amount_entry.get())
                price = float(price_entry.get())
                total_cost += amount
                total_position += amount * leverage / price

        avg_cost = total_cost * leverage / total_position if total_position > 0 else 0

        label_total_cost.config(text=f"总投入金额: {total_cost:.2f} USDT")
        label_avg_price.config(text=f"加权成本价: {avg_cost:.2f}")

    except Exception:
        label_total_cost.config(text="总投入金额: -")
        label_avg_price.config(text="加权成本价: -")


# GUI 主窗口
root = tk.Tk()
root.title("投资收益计算器")
root.geometry("420x550")
root.resizable(False, False)

# 输入框标签
tk.Label(root, text="初始资金:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
tk.Label(root, text="开仓价格:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
tk.Label(root, text="平仓价格:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
tk.Label(root, text="杠杆倍数:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
tk.Label(root, text="手续费率:").grid(row=4, column=0, padx=5, pady=5, sticky="e")

# 输入框
entry_entry = tk.Entry(root)
open_entry = tk.Entry(root)
close_entry = tk.Entry(root)
leverage_entry = tk.Entry(root)
fee_entry = tk.Entry(root)

entry_entry.grid(row=0, column=1, padx=5, pady=5)
open_entry.grid(row=1, column=1, padx=5, pady=5)
close_entry.grid(row=2, column=1, padx=5, pady=5)
leverage_entry.grid(row=3, column=1, padx=5, pady=5)
fee_entry.grid(row=4, column=1, padx=5, pady=5)

# 多空选择
direction_var = tk.StringVar(value="long")
tk.Label(root, text="方向:").grid(row=5, column=0, padx=5, pady=5, sticky="e")
tk.Radiobutton(root, text="做多", variable=direction_var, value="long").grid(row=5, column=1, sticky="w")
tk.Radiobutton(root, text="做空", variable=direction_var, value="short").grid(row=5, column=1, sticky="e")

# 补仓设置区域
tk.Label(root, text="补仓次数:").grid(row=6, column=0, padx=5, pady=5, sticky="e")
rebalance_count_entry = tk.Entry(root, width=10)
rebalance_count_entry.grid(row=6, column=1, padx=5, pady=5, sticky="w")
tk.Button(root, text="生成输入框", command=create_rebalance_inputs, bg="#2196F3", fg="white").grid(row=6, column=2, padx=5, pady=5)

# 补仓输入框容器
frame_rebalance_inputs = tk.Frame(root)
frame_rebalance_inputs.grid(row=7, column=0, columnspan=3, pady=10)

# 显示补仓后总金额 & 成本价
label_total_cost = tk.Label(root, text="总投入金额: -", font=("Arial", 10, "bold"))
label_total_cost.grid(row=8, column=0, columnspan=3, pady=5)

label_avg_price = tk.Label(root, text="加权成本价: -", font=("Arial", 10, "bold"))
label_avg_price.grid(row=9, column=0, columnspan=3, pady=5)

# 计算按钮
tk.Button(root, text="开始计算", command=run_calc, bg="#4CAF50", fg="white", font=("Arial", 12)).grid(row=10, column=0, columnspan=3, pady=15)

root.mainloop()
