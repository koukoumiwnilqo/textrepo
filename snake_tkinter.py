#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
贪吃蛇小游戏 - Python Tkinter 版本
====================================
功能说明：
- 键盘方向键 ↑ ↓ ← → 控制蛇的移动（使用 bind 语句绑定）
- 空格键 开始/暂停游戏
- 吃食物变长、加分（每个食物 +10 分）
- 撞墙或撞自己游戏结束
- 游戏结束后显示最终得分和重新开始按钮

技术特点：
- 使用 Python 标准库 Tkinter（无需额外安装）
- 使用 bind() 语句绑定键盘事件
- 使用 mainloop() 作为主循环
- 代码分层清晰，注释详细

运行方式：
直接运行此脚本：python snake_tkinter.py

作者：Trae AI Assistant
日期：2026-05-02
"""

# ==================== 导入必要模块 ====================
# Tkinter 是 Python 标准库，无需额外安装
try:
    import tkinter as tk
    from tkinter import messagebox
except ImportError:
    try:
        import Tkinter as tk  # Python 2 兼容性
        import tkMessageBox as messagebox
    except ImportError:
        print("错误：无法导入 Tkinter 模块！")
        print("Tkinter 是 Python 标准库，请确保你的 Python 安装完整。")
        import sys
        sys.exit(1)

import random

# ==================== 游戏配置参数 ====================
# 颜色定义
BG_COLOR = "#16213e"           # 背景色（深蓝色）
GRID_COLOR = "#1e2a4a"         # 网格线颜色
SNAKE_HEAD_COLOR = "#4ecca3"   # 蛇头颜色（亮绿色）
SNAKE_BODY_COLOR = "#45b393"   # 蛇身颜色（暗绿色）
FOOD_COLOR = "#ff6b6b"         # 食物颜色（红色）
SCORE_COLOR = "#f8b500"        # 分数颜色（金色）
TEXT_COLOR = "#eaeaea"          # 普通文字颜色
BUTTON_COLOR = "#4ecca3"        # 按钮颜色
BUTTON_TEXT_COLOR = "#16213e"   # 按钮文字颜色

# 游戏区域设置
GRID_SIZE = 20          # 每个格子的大小（像素）
GRID_COLS = 20          # 网格列数
GRID_ROWS = 20          # 网格行数
GAME_SPEED = 150        # 游戏速度（毫秒/帧），越小越快

# 方向常量
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# 相反方向映射（防止180度掉头）
OPPOSITE_DIRECTION = {
    UP: DOWN,
    DOWN: UP,
    LEFT: RIGHT,
    RIGHT: LEFT
}


class SnakeGame:
    """
    贪吃蛇游戏主类
    使用 Tkinter 实现 GUI
    """

    def __init__(self, root):
        """
        初始化游戏
        
        参数:
            root: Tkinter 根窗口实例
        """
        # 保存根窗口引用
        self.root = root
        self.root.title("贪吃蛇小游戏 - Tkinter 版")
        self.root.resizable(False, False)  # 禁止调整窗口大小
        
        # 游戏状态变量
        self.snake = []           # 蛇的身体坐标列表
        self.direction = RIGHT    # 当前移动方向
        self.next_direction = RIGHT  # 下一个方向（用于防止快速按键）
        self.food = None          # 食物坐标
        self.score = 0            # 当前分数
        
        # 游戏状态标志
        self.is_game_running = False   # 游戏是否在运行
        self.is_paused = False         # 游戏是否暂停
        self.is_game_over = False      # 游戏是否结束
        self.game_loop_id = None       # 主循环的 after() ID
        
        # 初始化 UI
        self.create_widgets()
        
        # 绑定键盘事件（关键：这就是你提到的 bind 语句！）
        self.bind_events()
        
        # 初始化游戏状态
        self.reset_game()
        
    def create_widgets(self):
        """
        创建所有 UI 组件
        """
        # ========== 顶部区域：标题和分数 ==========
        self.top_frame = tk.Frame(self.root, bg=BG_COLOR, padx=10, pady=10)
        self.top_frame.pack(fill=tk.X)
        
        # 标题
        self.title_label = tk.Label(
            self.top_frame,
            text="贪 吃 蛇",
            font=("Courier New", 28, "bold"),
            fg=SNAKE_HEAD_COLOR,
            bg=BG_COLOR
        )
        self.title_label.pack()
        
        # 分数显示
        self.score_label = tk.Label(
            self.top_frame,
            text="得分: 0",
            font=("Courier New", 18, "bold"),
            fg=SCORE_COLOR,
            bg=BG_COLOR
        )
        self.score_label.pack(pady=5)
        
        # ========== 游戏区域：Canvas 画布 ==========
        # 计算画布实际大小
        canvas_width = GRID_COLS * GRID_SIZE
        canvas_height = GRID_ROWS * GRID_SIZE
        
        self.canvas = tk.Canvas(
            self.root,
            width=canvas_width,
            height=canvas_height,
            bg=BG_COLOR,
            highlightbackground=SNAKE_HEAD_COLOR,  # 边框颜色
            highlightthickness=3                      # 边框宽度
        )
        self.canvas.pack(padx=10, pady=5)
        
        # ========== 底部区域：操作说明和按钮 ==========
        self.bottom_frame = tk.Frame(self.root, bg=BG_COLOR, padx=10, pady=10)
        self.bottom_frame.pack(fill=tk.X)
        
        # 操作说明
        instructions = [
            "方向键 ↑ ↓ ← → : 控制移动",
            "空格键 : 开始/暂停",
            "R 键 : 重新开始"
        ]
        
        for line in instructions:
            tk.Label(
                self.bottom_frame,
                text=line,
                font=("Courier New", 10),
                fg=TEXT_COLOR,
                bg=BG_COLOR
            ).pack()
        
        # 重新开始按钮（初始隐藏，游戏结束时显示）
        self.restart_button = tk.Button(
            self.bottom_frame,
            text="重新开始",
            font=("Courier New", 14, "bold"),
            fg=BUTTON_TEXT_COLOR,
            bg=BUTTON_COLOR,
            activebackground=SNAKE_BODY_COLOR,
            relief=tk.RAISED,
            padx=20,
            pady=5,
            command=self.reset_game  # 点击时调用重置游戏
        )
        self.restart_button.pack(pady=10)
        self.restart_button.pack_forget()  # 初始隐藏
        
    def bind_events(self):
        """
        绑定键盘事件
        这就是你提到的 bind 语句！
        
        Tkinter 的 bind 方法格式：
            widget.bind(event, callback)
        
        事件格式：
            <Key>        - 任意按键
            <Up>         - 上方向键
            <Down>       - 下方向键
            <Left>       - 左方向键
            <Right>      - 右方向键
            <space>      - 空格键
            <KeyPress-r> - R 键
        """
        # 绑定方向键
        self.root.bind("<Up>", self.on_key_press)
        self.root.bind("<Down>", self.on_key_press)
        self.root.bind("<Left>", self.on_key_press)
        self.root.bind("<Right>", self.on_key_press)
        
        # 绑定空格键（暂停/继续）
        self.root.bind("<space>", self.on_key_press)
        
        # 绑定 R 键（重新开始）
        self.root.bind("<KeyPress-r>", self.on_key_press)
        self.root.bind("<KeyPress-R>", self.on_key_press)  # 大写 R
        
        # 绑定 ESC 键（退出）
        self.root.bind("<Escape>", lambda e: self.root.quit())
        
    def reset_game(self):
        """
        重置游戏状态（开始新游戏）
        """
        # 停止之前的游戏循环（如果有）
        if self.game_loop_id is not None:
            self.root.after_cancel(self.game_loop_id)
            self.game_loop_id = None
        
        # 初始化蛇：从中间开始，向右移动，初始长度3
        start_x = GRID_COLS // 2
        start_y = GRID_ROWS // 2
        
        self.snake = [
            (start_x, start_y),       # 蛇头
            (start_x - 1, start_y),   # 身体1
            (start_x - 2, start_y)    # 身体2
        ]
        
        # 重置方向
        self.direction = RIGHT
        self.next_direction = RIGHT
        
        # 重置分数
        self.score = 0
        self.update_score_display()
        
        # 生成初始食物
        self.generate_food()
        
        # 重置游戏状态
        self.is_game_running = False
        self.is_paused = False
        self.is_game_over = False
        
        # 隐藏重新开始按钮
        self.restart_button.pack_forget()
        
        # 重新绘制游戏
        self.draw()
        
    def generate_food(self):
        """
        生成随机食物位置
        确保食物不会出现在蛇身上
        """
        while True:
            # 在网格范围内随机生成坐标
            food_x = random.randint(0, GRID_COLS - 1)
            food_y = random.randint(0, GRID_ROWS - 1)
            self.food = (food_x, food_y)
            
            # 检查食物是否在蛇身上，如果是则重新生成
            if self.food not in self.snake:
                break
                
    def on_key_press(self, event):
        """
        键盘事件处理回调函数
        当用户按下绑定的按键时，Tkinter 会调用此函数
        
        参数:
            event: Tkinter 事件对象，包含按键信息
                event.keysym: 按键名称（如 'Up', 'Down', 'space' 等）
                event.keycode: 按键码
        """
        key = event.keysym
        
        # 方向键处理
        if key == 'Up':
            # 防止180度掉头（当前向下时不能直接向上）
            if self.direction != OPPOSITE_DIRECTION[UP]:
                self.next_direction = UP
            # 如果游戏未运行，按方向键开始游戏
            if not self.is_game_running and not self.is_game_over:
                self.start_game()
                
        elif key == 'Down':
            if self.direction != OPPOSITE_DIRECTION[DOWN]:
                self.next_direction = DOWN
            if not self.is_game_running and not self.is_game_over:
                self.start_game()
                
        elif key == 'Left':
            if self.direction != OPPOSITE_DIRECTION[LEFT]:
                self.next_direction = LEFT
            if not self.is_game_running and not self.is_game_over:
                self.start_game()
                
        elif key == 'Right':
            if self.direction != OPPOSITE_DIRECTION[RIGHT]:
                self.next_direction = RIGHT
            if not self.is_game_running and not self.is_game_over:
                self.start_game()
                
        # 空格键：暂停/继续 或 开始游戏
        elif key == 'space':
            if self.is_game_over:
                # 游戏结束时按空格重新开始
                self.reset_game()
            elif self.is_game_running:
                # 游戏进行中按空格暂停/继续
                self.toggle_pause()
            else:
                # 游戏未开始时按空格开始
                self.start_game()
                
        # R 键：重新开始
        elif key.lower() == 'r':
            self.reset_game()
            
    def start_game(self):
        """
        开始游戏
        启动主循环（mainloop 的周期性调用）
        """
        if self.is_game_running or self.is_game_over:
            return
        
        self.is_game_running = True
        self.is_paused = False
        
        # 启动游戏主循环
        # 使用 Tkinter 的 after() 方法实现定时调用
        # 这相当于游戏的 mainloop
        self.game_loop()
        
    def toggle_pause(self):
        """
        切换暂停/继续状态
        """
        self.is_paused = not self.is_paused
        # 暂停时不需要做其他事情，主循环会检查 is_paused 标志
        # 但我们需要重新绘制以显示暂停提示
        self.draw()
        
    def game_loop(self):
        """
        游戏主循环
        使用 Tkinter 的 after() 方法周期性调用自身
        
        这是游戏的核心逻辑循环，相当于：
            while True:
                update()
                draw()
                wait(delay)
        """
        # 如果游戏暂停或结束，不更新但继续循环
        if not self.is_paused and not self.is_game_over:
            # 更新游戏状态
            self.update()
            
            # 重新绘制
            self.draw()
        
        # 安排下一次调用（形成循环）
        # 这就是游戏的 mainloop 机制
        if self.is_game_running:
            self.game_loop_id = self.root.after(GAME_SPEED, self.game_loop)
            
    def update(self):
        """
        更新游戏状态
        包括：蛇的移动、碰撞检测、食物检测
        """
        # 更新方向（应用用户的按键输入）
        # 使用 next_direction 是为了防止快速按键导致的问题
        self.direction = self.next_direction
        
        # 获取蛇头
        head_x, head_y = self.snake[0]
        
        # 计算新蛇头位置
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)
        
        # 检查碰撞（撞墙或撞自己）
        if self.check_collision(new_head):
            self.game_over()
            return
        
        # 将新蛇头添加到蛇的前面
        self.snake.insert(0, new_head)
        
        # 检查是否吃到食物
        if new_head == self.food:
            # 吃到食物：加分，生成新食物
            self.score += 10
            self.update_score_display()
            self.generate_food()
            # 注意：这里不删除蛇尾，所以蛇身变长了！
        else:
            # 没吃到食物：删除蛇尾，保持长度不变
            self.snake.pop()
            
    def check_collision(self, head):
        """
        检查碰撞（撞墙或撞自己）
        
        参数:
            head: 蛇头坐标 (x, y)
            
        返回:
            bool: True 表示发生碰撞，False 表示没有碰撞
        """
        head_x, head_y = head
        
        # 检查撞墙
        if head_x < 0 or head_x >= GRID_COLS or head_y < 0 or head_y >= GRID_ROWS:
            return True
        
        # 检查撞自己（蛇头撞到身体）
        # 注意：new_head 还没加入 snake，所以检查整个 snake 列表
        if head in self.snake:
            return True
        
        return False
        
    def game_over(self):
        """
        游戏结束处理
        """
        self.is_game_over = True
        self.is_game_running = False
        
        # 停止游戏循环
        if self.game_loop_id is not None:
            self.root.after_cancel(self.game_loop_id)
            self.game_loop_id = None
        
        # 显示重新开始按钮
        self.restart_button.pack(pady=10)
        
        # 重新绘制（显示游戏结束状态）
        self.draw()
        
        # 弹出消息框提示
        # 可选：如果不想要弹窗，可以注释掉下面这行
        # messagebox.showinfo("游戏结束", f"最终得分: {self.score}\n\n点击确定或按 R 键重新开始")
        
    def update_score_display(self):
        """
        更新分数显示
        """
        self.score_label.config(text=f"得分: {self.score}")
        
    def draw(self):
        """
        绘制整个游戏画面
        """
        # 清空画布
        self.canvas.delete(tk.ALL)
        
        # 绘制网格线（可选）
        self.draw_grid()
        
        # 绘制食物
        self.draw_food()
        
        # 绘制蛇
        self.draw_snake()
        
        # 如果暂停，绘制暂停提示
        if self.is_paused and not self.is_game_over:
            self.draw_pause_overlay()
        
        # 如果游戏结束，绘制结束提示
        if self.is_game_over:
            self.draw_game_over_overlay()
            
    def draw_grid(self):
        """
        绘制网格线（辅助定位）
        """
        # 垂直线
        for x in range(0, GRID_COLS + 1):
            self.canvas.create_line(
                x * GRID_SIZE, 0,
                x * GRID_SIZE, GRID_ROWS * GRID_SIZE,
                fill=GRID_COLOR,
                width=1
            )
        
        # 水平线
        for y in range(0, GRID_ROWS + 1):
            self.canvas.create_line(
                0, y * GRID_SIZE,
                GRID_COLS * GRID_SIZE, y * GRID_SIZE,
                fill=GRID_COLOR,
                width=1
            )
            
    def draw_snake(self):
        """
        绘制蛇（蛇头和蛇身用不同颜色）
        """
        # 绘制蛇身（从第二个开始，因为第一个是头）
        for i, (x, y) in enumerate(self.snake[1:], 1):
            # 计算实际像素位置（加一点内边距让方块之间有间隙）
            padding = 2
            x1 = x * GRID_SIZE + padding
            y1 = y * GRID_SIZE + padding
            x2 = (x + 1) * GRID_SIZE - padding
            y2 = (y + 1) * GRID_SIZE - padding
            
            # 绘制矩形
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=SNAKE_BODY_COLOR,
                outline=SNAKE_BODY_COLOR  # 边框颜色和填充色相同
            )
        
        # 绘制蛇头（用不同颜色）
        if self.snake:
            head_x, head_y = self.snake[0]
            padding = 2
            x1 = head_x * GRID_SIZE + padding
            y1 = head_y * GRID_SIZE + padding
            x2 = (head_x + 1) * GRID_SIZE - padding
            y2 = (head_y + 1) * GRID_SIZE - padding
            
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=SNAKE_HEAD_COLOR,
                outline=SNAKE_HEAD_COLOR
            )
            
    def draw_food(self):
        """
        绘制食物
        """
        if self.food is None:
            return
        
        food_x, food_y = self.food
        padding = 2
        x1 = food_x * GRID_SIZE + padding
        y1 = food_y * GRID_SIZE + padding
        x2 = (food_x + 1) * GRID_SIZE - padding
        y2 = (food_y + 1) * GRID_SIZE - padding
        
        # 绘制食物（可以用矩形或椭圆）
        self.canvas.create_oval(
            x1, y1, x2, y2,
            fill=FOOD_COLOR,
            outline=FOOD_COLOR
        )
        
    def draw_pause_overlay(self):
        """
        绘制暂停遮罩和文字
        """
        # 绘制半透明遮罩（Tkinter Canvas 不直接支持透明度，用文字替代）
        center_x = GRID_COLS * GRID_SIZE // 2
        center_y = GRID_ROWS * GRID_SIZE // 2
        
        # 暂停文字
        self.canvas.create_text(
            center_x, center_y - 15,
            text="游戏暂停",
            font=("Courier New", 28, "bold"),
            fill=SCORE_COLOR
        )
        
        self.canvas.create_text(
            center_x, center_y + 25,
            text="按空格键继续",
            font=("Courier New", 14),
            fill=TEXT_COLOR
        )
        
    def draw_game_over_overlay(self):
        """
        绘制游戏结束遮罩和文字
        """
        center_x = GRID_COLS * GRID_SIZE // 2
        center_y = GRID_ROWS * GRID_SIZE // 2
        
        # 游戏结束文字
        self.canvas.create_text(
            center_x, center_y - 40,
            text="游戏结束",
            font=("Courier New", 32, "bold"),
            fill=FOOD_COLOR
        )
        
        # 最终得分
        self.canvas.create_text(
            center_x, center_y,
            text=f"最终得分: {self.score}",
            font=("Courier New", 20, "bold"),
            fill=SCORE_COLOR
        )
        
        # 提示文字
        self.canvas.create_text(
            center_x, center_y + 35,
            text="按 R 键或点击按钮重新开始",
            font=("Courier New", 12),
            fill=TEXT_COLOR
        )


# ==================== 程序入口点 ====================
def main():
    """
    主函数：创建游戏窗口并启动主循环
    """
    print("=" * 50)
    print("  贪吃蛇小游戏 - Tkinter 版")
    print("=" * 50)
    print("\n技术特点：")
    print("  - 使用 Python 标准库 Tkinter（无需额外安装）")
    print("  - 使用 bind() 语句绑定键盘事件")
    print("  - 使用 mainloop() 作为主循环")
    print("\n操作说明：")
    print("  - 方向键 ↑ ↓ ← → : 控制蛇的移动")
    print("  - 空格键 : 开始/暂停游戏")
    print("  - R 键 : 重新开始")
    print("  - ESC 键 : 退出游戏")
    print("\n游戏规则：")
    print("  - 吃红色食物可以变长和加分（+10分）")
    print("  - 撞墙或撞到自己游戏结束")
    print("\n游戏窗口已启动...")
    print("=" * 50)
    
    # 创建 Tkinter 根窗口
    root = tk.Tk()
    
    # 创建游戏实例
    game = SnakeGame(root)
    
    # 启动 Tkinter 主循环
    # 这就是你提到的 root.mainloop()！
    root.mainloop()


if __name__ == '__main__':
    main()
