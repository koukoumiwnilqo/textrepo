#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
贪吃蛇小游戏 - Python Pygame 版本
====================================
功能说明：
- 键盘方向键 ↑ ↓ ← → 控制蛇的移动
- 空格键 开始/暂停游戏
- 吃食物变长、加分（每个食物 +10 分）
- 撞墙或撞自己游戏结束
- 游戏结束后显示最终得分和重新开始按钮

运行方式：
1. 确保已安装 pygame：pip install pygame
2. 运行此脚本：python snake_game.py

作者：Trae AI Assistant
日期：2026-05-01
"""

# ==================== 导入必要模块 ====================
import pygame
import random
import sys

# 检查 pygame 是否可用
try:
    pygame.init()
except pygame.error:
    print("错误：pygame 未安装或初始化失败！")
    print("请先安装 pygame：pip install pygame")
    sys.exit(1)

# ==================== 游戏配置参数 ====================
# 颜色定义（RGB格式）
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (78, 204, 163)       # 蛇头颜色
DARK_GREEN = (69, 179, 147)  # 蛇身颜色
RED = (255, 107, 107)         # 食物颜色
DARK_BLUE = (22, 33, 62)      # 背景色
GOLD = (248, 181, 0)          # 分数颜色
GRAY = (160, 160, 160)        # 说明文字颜色
OVERLAY = (0, 0, 0, 180)      # 遮罩层颜色（带透明度）

# 屏幕和网格设置
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 600
GRID_SIZE = 20  # 每个格子的大小
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE    # 网格列数
GRID_HEIGHT = (SCREEN_HEIGHT - 100) // GRID_SIZE  # 网格行数（留出顶部分数区域）

# 游戏速度（毫秒/帧），越小越快
GAME_SPEED = 150

# 方向常量
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# 相反方向映射（用于防止180度掉头）
OPPOSITE = {
    UP: DOWN,
    DOWN: UP,
    LEFT: RIGHT,
    RIGHT: LEFT
}


class SnakeGame:
    """
    贪吃蛇游戏主类
    负责游戏的初始化、更新、渲染和事件处理
    """

    def __init__(self):
        """
        初始化游戏
        """
        # 初始化 pygame 显示
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("贪吃蛇小游戏 - Pygame 版")
        
        # 时钟（用于控制游戏速度）
        self.clock = pygame.time.Clock()
        
        # 字体设置
        self.title_font = pygame.font.SysFont('couriernew', 36, bold=True)
        self.score_font = pygame.font.SysFont('couriernew', 24, bold=True)
        self.info_font = pygame.font.SysFont('couriernew', 16)
        self.button_font = pygame.font.SysFont('couriernew', 20, bold=True)
        
        # 游戏状态变量
        self.reset_game()
        
        # 游戏状态标志
        self.is_running = True      # 游戏主循环是否运行
        self.is_game_over = False   # 游戏是否结束
        self.is_paused = False      # 游戏是否暂停

    def reset_game(self):
        """
        重置游戏状态（用于开始新游戏）
        """
        # 初始化蛇：从中间开始，向右移动，初始长度3
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        
        self.snake = [
            (start_x, start_y),       # 蛇头
            (start_x - 1, start_y),   # 身体1
            (start_x - 2, start_y)    # 身体2
        ]
        
        # 初始方向向右
        self.direction = RIGHT
        self.next_direction = RIGHT  # 下一个方向（用于防止快速按键导致的问题）
        
        # 初始化分数
        self.score = 0
        
        # 生成初始食物
        self.generate_food()
        
        # 重置游戏状态
        self.is_game_over = False
        self.is_paused = False

    def generate_food(self):
        """
        生成随机食物位置
        确保食物不会出现在蛇身上
        """
        while True:
            # 随机生成位置（在网格范围内）
            food_x = random.randint(0, GRID_WIDTH - 1)
            food_y = random.randint(0, GRID_HEIGHT - 1)
            self.food = (food_x, food_y)
            
            # 检查食物是否在蛇身上，如果是则重新生成
            if self.food not in self.snake:
                break

    def handle_events(self):
        """
        处理键盘和鼠标事件
        这是游戏的事件绑定（bind）逻辑
        """
        for event in pygame.event.get():
            # 窗口关闭事件
            if event.type == pygame.QUIT:
                self.is_running = False
                
            # 键盘按下事件
            elif event.type == pygame.KEYDOWN:
                self.handle_keypress(event.key)
                
            # 鼠标点击事件（用于点击重新开始按钮）
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.is_game_over:
                    self.handle_restart_click(event.pos)

    def handle_keypress(self, key):
        """
        处理键盘按键事件
        
        参数:
            key: pygame 按键常量（如 pygame.K_UP）
        """
        # 方向键控制
        if key == pygame.K_UP:
            # 防止180度掉头（当前向下时不能直接向上）
            if self.direction != OPPOSITE[UP]:
                self.next_direction = UP
            # 如果游戏未开始，按方向键开始游戏
            if not self.is_game_over and not self.is_paused and len(self.snake) == 3:
                pass  # 由游戏循环控制开始
                
        elif key == pygame.K_DOWN:
            if self.direction != OPPOSITE[DOWN]:
                self.next_direction = DOWN
                
        elif key == pygame.K_LEFT:
            if self.direction != OPPOSITE[LEFT]:
                self.next_direction = LEFT
                
        elif key == pygame.K_RIGHT:
            if self.direction != OPPOSITE[RIGHT]:
                self.next_direction = RIGHT
                
        # 空格键：暂停/继续 或 开始游戏
        elif key == pygame.K_SPACE:
            if self.is_game_over:
                # 游戏结束时按空格重新开始
                self.reset_game()
            else:
                # 游戏进行中按空格暂停/继续
                self.is_paused = not self.is_paused
                
        # ESC 键：退出游戏
        elif key == pygame.K_ESCAPE:
            self.is_running = False

    def handle_restart_click(self, pos):
        """
        处理重新开始按钮的点击事件
        
        参数:
            pos: 鼠标点击位置 (x, y)
        """
        # 按钮区域（与 draw_restart_button 中的坐标一致）
        button_x = SCREEN_WIDTH // 2 - 80
        button_y = SCREEN_HEIGHT // 2 + 50
        button_width = 160
        button_height = 50
        
        # 检查点击是否在按钮范围内
        if (button_x <= pos[0] <= button_x + button_width and
            button_y <= pos[1] <= button_y + button_height):
            self.reset_game()

    def update(self):
        """
        更新游戏状态（每帧调用一次）
        这是游戏的核心逻辑
        """
        # 如果游戏结束或暂停，不更新
        if self.is_game_over or self.is_paused:
            return
        
        # 更新方向（应用用户的按键输入）
        self.direction = self.next_direction
        
        # 获取蛇头
        head_x, head_y = self.snake[0]
        
        # 计算新蛇头位置
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)
        
        # 检查碰撞（撞墙或撞自己）
        if self.check_collision(new_head):
            self.is_game_over = True
            return
        
        # 将新蛇头添加到蛇的前面
        self.snake.insert(0, new_head)
        
        # 检查是否吃到食物
        if new_head == self.food:
            # 吃到食物：加分，生成新食物，不移除蛇尾（蛇变长）
            self.score += 10
            self.generate_food()
        else:
            # 没吃到食物：移除蛇尾（保持长度不变）
            self.snake.pop()

    def check_collision(self, head):
        """
        检查碰撞（撞墙或撞自己）
        
        参数:
            head: 蛇头位置 (x, y)
            
        返回:
            bool: True 表示发生碰撞，False 表示没有碰撞
        """
        head_x, head_y = head
        
        # 检查撞墙
        if head_x < 0 or head_x >= GRID_WIDTH or head_y < 0 or head_y >= GRID_HEIGHT:
            return True
        
        # 检查撞自己（蛇头撞到身体）
        # 注意：不检查刚添加的头，只检查现有的蛇身
        if head in self.snake:
            return True
        
        return False

    def render(self):
        """
        渲染游戏画面（每帧调用一次）
        """
        # 填充背景色
        self.screen.fill(DARK_BLUE)
        
        # 绘制顶部区域（标题和分数）
        self.draw_header()
        
        # 绘制游戏区域
        self.draw_game_area()
        
        # 绘制网格线（可选，帮助定位）
        self.draw_grid()
        
        # 绘制蛇
        self.draw_snake()
        
        # 绘制食物
        self.draw_food()
        
        # 如果暂停，显示暂停提示
        if self.is_paused and not self.is_game_over:
            self.draw_pause_overlay()
        
        # 如果游戏结束，显示结束界面
        if self.is_game_over:
            self.draw_game_over()
        
        # 绘制底部操作说明
        self.draw_instructions()
        
        # 更新显示（这是 pygame 的 mainloop 刷新）
        pygame.display.flip()

    def draw_header(self):
        """
        绘制顶部标题和分数区域
        """
        # 绘制标题
        title_text = self.title_font.render("贪 吃 蛇", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 30))
        self.screen.blit(title_text, title_rect)
        
        # 绘制分数
        score_text = self.score_font.render(f"得分: {self.score}", True, GOLD)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 65))
        self.screen.blit(score_text, score_rect)
        
        # 绘制分隔线
        pygame.draw.line(self.screen, GREEN, (20, 85), (SCREEN_WIDTH - 20, 85), 2)

    def draw_game_area(self):
        """
        绘制游戏区域背景
        """
        # 游戏区域的 y 偏移（留出顶部空间）
        self.offset_y = 100
        
        # 绘制游戏区域边框
        pygame.draw.rect(
            self.screen, GREEN,
            (5, self.offset_y - 5, 
             SCREEN_WIDTH - 10, GRID_HEIGHT * GRID_SIZE + 10),
            2
        )

    def draw_grid(self):
        """
        绘制网格线（辅助定位，可选择是否显示）
        """
        offset_y = self.offset_y
        
        # 垂直线
        for x in range(0, SCREEN_WIDTH + 1, GRID_SIZE):
            pygame.draw.line(
                self.screen, (30, 40, 80),
                (x, offset_y), (x, offset_y + GRID_HEIGHT * GRID_SIZE),
                1
            )
        
        # 水平线
        for y in range(0, GRID_HEIGHT + 1):
            pygame.draw.line(
                self.screen, (30, 40, 80),
                (0, offset_y + y * GRID_SIZE),
                (SCREEN_WIDTH, offset_y + y * GRID_SIZE),
                1
            )

    def draw_snake(self):
        """
        绘制蛇（蛇头和蛇身用不同颜色区分）
        """
        offset_y = self.offset_y
        
        # 绘制蛇身（从第二个开始，因为第一个是头）
        for i, (x, y) in enumerate(self.snake[1:], 1):
            # 计算实际像素位置（加一点内边距让方块之间有间隙）
            padding = 1
            rect = pygame.Rect(
                x * GRID_SIZE + padding,
                offset_y + y * GRID_SIZE + padding,
                GRID_SIZE - padding * 2,
                GRID_SIZE - padding * 2
            )
            pygame.draw.rect(self.screen, DARK_GREEN, rect)
        
        # 绘制蛇头（用不同颜色）
        if self.snake:
            head_x, head_y = self.snake[0]
            padding = 1
            head_rect = pygame.Rect(
                head_x * GRID_SIZE + padding,
                offset_y + head_y * GRID_SIZE + padding,
                GRID_SIZE - padding * 2,
                GRID_SIZE - padding * 2
            )
            pygame.draw.rect(self.screen, GREEN, head_rect)

    def draw_food(self):
        """
        绘制食物
        """
        offset_y = self.offset_y
        
        food_x, food_y = self.food
        padding = 1
        food_rect = pygame.Rect(
            food_x * GRID_SIZE + padding,
            offset_y + food_y * GRID_SIZE + padding,
            GRID_SIZE - padding * 2,
            GRID_SIZE - padding * 2
        )
        pygame.draw.rect(self.screen, RED, food_rect)

    def draw_pause_overlay(self):
        """
        绘制暂停遮罩层
        """
        # 创建半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(OVERLAY)
        self.screen.blit(overlay, (0, 0))
        
        # 绘制暂停文字
        pause_text = self.title_font.render("游戏暂停", True, GOLD)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(pause_text, pause_rect)
        
        hint_text = self.info_font.render("按空格键继续", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(hint_text, hint_rect)

    def draw_game_over(self):
        """
        绘制游戏结束界面
        """
        # 创建半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(OVERLAY)
        self.screen.blit(overlay, (0, 0))
        
        # 绘制游戏结束标题
        over_text = self.title_font.render("游戏结束", True, RED)
        over_rect = over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60))
        self.screen.blit(over_text, over_rect)
        
        # 绘制最终得分
        final_text = self.score_font.render(f"最终得分: {self.score}", True, GOLD)
        final_rect = final_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(final_text, final_rect)
        
        # 绘制重新开始按钮
        self.draw_restart_button()

    def draw_restart_button(self):
        """
        绘制重新开始按钮
        """
        button_x = SCREEN_WIDTH // 2 - 80
        button_y = SCREEN_HEIGHT // 2 + 50
        button_width = 160
        button_height = 50
        
        # 绘制按钮背景
        button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        pygame.draw.rect(self.screen, GREEN, button_rect, border_radius=8)
        pygame.draw.rect(self.screen, DARK_GREEN, button_rect, 3, border_radius=8)
        
        # 绘制按钮文字
        button_text = self.button_font.render("重新开始", True, DARK_BLUE)
        text_rect = button_text.get_rect(center=button_rect.center)
        self.screen.blit(button_text, text_rect)

    def draw_instructions(self):
        """
        绘制底部操作说明
        """
        instructions = [
            "方向键 ↑ ↓ ← → : 控制移动",
            "空格键 : 开始/暂停",
            "ESC 键 : 退出游戏"
        ]
        
        y = SCREEN_HEIGHT - 65
        for line in instructions:
            text = self.info_font.render(line, True, GRAY)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(text, text_rect)
            y += 20

    def run(self):
        """
        游戏主循环（mainloop）
        这是游戏的核心入口点
        """
        # 游戏主循环
        while self.is_running:
            # 1. 处理事件（键盘、鼠标等）
            self.handle_events()
            
            # 2. 更新游戏状态
            self.update()
            
            # 3. 渲染画面
            self.render()
            
            # 4. 控制游戏速度（帧率）
            self.clock.tick(1000 // GAME_SPEED if GAME_SPEED > 0 else 60)
        
        # 退出游戏
        pygame.quit()
        sys.exit()


# ==================== 程序入口点 ====================
if __name__ == '__main__':
    """
    主函数：创建游戏实例并运行
    """
    print("=" * 50)
    print("  贪吃蛇小游戏 - Pygame 版")
    print("=" * 50)
    print("\n操作说明：")
    print("  - 方向键 ↑ ↓ ← → : 控制蛇的移动")
    print("  - 空格键 : 开始/暂停游戏")
    print("  - ESC 键 : 退出游戏")
    print("\n游戏规则：")
    print("  - 吃红色食物方块可以变长和加分（+10分）")
    print("  - 撞墙或撞到自己游戏结束")
    print("  - 游戏结束后按空格或点击按钮重新开始")
    print("\n游戏窗口已启动...")
    print("=" * 50)
    
    # 创建游戏实例并运行
    game = SnakeGame()
    game.run()
