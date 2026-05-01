/**
 * 贪吃蛇小游戏 - JavaScript 游戏逻辑
 * 
 * 功能说明：
 * - 键盘方向键控制蛇的移动
 * - 吃食物变长、加分
 * - 撞墙或撞自己游戏结束
 * - 实时显示分数
 * - 支持重新开始游戏
 */

// ==================== 游戏配置参数 ====================
const CONFIG = {
    canvasWidth: 400,      // 画布宽度
    canvasHeight: 400,     // 画布高度
    gridSize: 20,           // 网格大小（每个方块的大小）
    gameSpeed: 150          // 游戏速度（毫秒/帧），越小越快
};

// 计算网格行列数
const GRID_COLS = CONFIG.canvasWidth / CONFIG.gridSize;
const GRID_ROWS = CONFIG.canvasHeight / CONFIG.gridSize;

// ==================== 游戏状态变量 ====================
let canvas;         // 画布元素
let ctx;            // 画布上下文
let scoreElement;   // 分数显示元素
let gameOverElement; // 游戏结束遮罩层
let finalScoreElement; // 最终分数显示元素
let restartButton;  // 重新开始按钮

let snake;          // 蛇的身体数组
let direction;      // 当前移动方向
let nextDirection;  // 下一个移动方向（用于防止180度转向）
let food;           // 食物位置
let score;          // 当前分数
let gameLoop;       // 游戏循环定时器
let isGameRunning;  // 游戏是否正在运行
let isPaused;       // 游戏是否暂停

// 方向常量
const DIRECTIONS = {
    UP: { x: 0, y: -1 },
    DOWN: { x: 0, y: 1 },
    LEFT: { x: -1, y: 0 },
    RIGHT: { x: 1, y: 0 }
};

// ==================== 初始化函数 ====================

/**
 * 页面加载完成后初始化游戏
 */
window.onload = function() {
    initGameElements();
    initGameState();
    bindEventListeners();
    drawGame();
};

/**
 * 初始化游戏元素（DOM元素和画布）
 */
function initGameElements() {
    // 获取DOM元素
    canvas = document.getElementById('gameCanvas');
    scoreElement = document.getElementById('score');
    gameOverElement = document.getElementById('gameOver');
    finalScoreElement = document.getElementById('finalScore');
    restartButton = document.getElementById('restartBtn');

    // 设置画布尺寸
    canvas.width = CONFIG.canvasWidth;
    canvas.height = CONFIG.canvasHeight;

    // 获取2D绘图上下文
    ctx = canvas.getContext('2d');
}

/**
 * 初始化游戏状态
 */
function initGameState() {
    // 初始化蛇：从中间开始，向右移动，初始长度3
    const startX = Math.floor(GRID_COLS / 2);
    const startY = Math.floor(GRID_ROWS / 2);
    
    snake = [
        { x: startX, y: startY },       // 蛇头
        { x: startX - 1, y: startY },   // 身体1
        { x: startX - 2, y: startY }    // 身体2
    ];

    // 初始方向向右
    direction = DIRECTIONS.RIGHT;
    nextDirection = DIRECTIONS.RIGHT;

    // 初始化分数
    score = 0;
    updateScoreDisplay();

    // 生成初始食物
    generateFood();

    // 游戏状态
    isGameRunning = false;
    isPaused = false;

    // 隐藏游戏结束遮罩
    hideGameOver();
}

// ==================== 事件监听函数 ====================

/**
 * 绑定事件监听器
 */
function bindEventListeners() {
    // 键盘事件监听
    document.addEventListener('keydown', handleKeyPress);

    // 重新开始按钮点击事件
    restartButton.addEventListener('click', restartGame);
}

/**
 * 处理键盘按键事件
 * @param {KeyboardEvent} event - 键盘事件对象
 */
function handleKeyPress(event) {
    // 方向键控制
    switch(event.key) {
        case 'ArrowUp':
            event.preventDefault();
            if (direction !== DIRECTIONS.DOWN) {
                nextDirection = DIRECTIONS.UP;
            }
            if (!isGameRunning) startGame();
            break;
            
        case 'ArrowDown':
            event.preventDefault();
            if (direction !== DIRECTIONS.UP) {
                nextDirection = DIRECTIONS.DOWN;
            }
            if (!isGameRunning) startGame();
            break;
            
        case 'ArrowLeft':
            event.preventDefault();
            if (direction !== DIRECTIONS.RIGHT) {
                nextDirection = DIRECTIONS.LEFT;
            }
            if (!isGameRunning) startGame();
            break;
            
        case 'ArrowRight':
            event.preventDefault();
            if (direction !== DIRECTIONS.LEFT) {
                nextDirection = DIRECTIONS.RIGHT;
            }
            if (!isGameRunning) startGame();
            break;
            
        case ' ':
            event.preventDefault();
            if (isGameRunning) {
                togglePause();
            } else {
                startGame();
            }
            break;
    }
}

// ==================== 游戏控制函数 ====================

/**
 * 开始游戏
 */
function startGame() {
    if (isGameRunning) return;
    
    isGameRunning = true;
    isPaused = false;
    gameLoop = setInterval(updateGame, CONFIG.gameSpeed);
}

/**
 * 暂停/继续游戏
 */
function togglePause() {
    isPaused = !isPaused;
}

/**
 * 结束游戏
 */
function endGame() {
    isGameRunning = false;
    clearInterval(gameLoop);
    showGameOver();
}

/**
 * 重新开始游戏
 */
function restartGame() {
    clearInterval(gameLoop);
    initGameState();
    drawGame();
}

// ==================== 游戏逻辑更新函数 ====================

/**
 * 更新游戏状态（每帧调用）
 */
function updateGame() {
    if (isPaused) return;

    // 更新方向（防止180度转向）
    direction = nextDirection;

    // 移动蛇
    moveSnake();

    // 检查碰撞
    if (checkCollision()) {
        endGame();
        return;
    }

    // 检查是否吃到食物
    if (checkFoodCollision()) {
        eatFood();
    }

    // 重绘游戏
    drawGame();
}

/**
 * 移动蛇
 */
function moveSnake() {
    // 计算新的蛇头位置
    const newHead = {
        x: snake[0].x + direction.x,
        y: snake[0].y + direction.y
    };

    // 将新头添加到蛇的前面
    snake.unshift(newHead);

    // 如果没有吃到食物，移除蛇尾（保持长度不变）
    // 如果吃到食物，不移除蛇尾（蛇变长）
    // 吃食物的逻辑在 eatFood() 中处理，这里先不移除
}

/**
 * 检查碰撞（撞墙或撞自己）
 * @returns {boolean} 是否发生碰撞
 */
function checkCollision() {
    const head = snake[0];

    // 检查撞墙
    if (head.x < 0 || head.x >= GRID_COLS || head.y < 0 || head.y >= GRID_ROWS) {
        return true;
    }

    // 检查撞自己（蛇头撞到身体）
    for (let i = 1; i < snake.length; i++) {
        if (head.x === snake[i].x && head.y === snake[i].y) {
            return true;
        }
    }

    return false;
}

/**
 * 检查是否吃到食物
 * @returns {boolean} 是否吃到食物
 */
function checkFoodCollision() {
    const head = snake[0];
    return head.x === food.x && head.y === food.y;
}

/**
 * 吃食物处理
 */
function eatFood() {
    // 增加分数
    score += 10;
    updateScoreDisplay();

    // 生成新的食物
    generateFood();

    // 注意：蛇已经在 moveSnake() 中添加了新头，
    // 这里不需要做任何额外操作来让蛇变长，
    // 因为我们不移除蛇尾即可
}

// ==================== 食物生成函数 ====================

/**
 * 生成随机食物位置
 * 确保食物不会出现在蛇身上
 */
function generateFood() {
    let newFood;
    let isOnSnake;

    do {
        // 随机生成位置
        newFood = {
            x: Math.floor(Math.random() * GRID_COLS),
            y: Math.floor(Math.random() * GRID_ROWS)
        };

        // 检查是否在蛇身上
        isOnSnake = false;
        for (let i = 0; i < snake.length; i++) {
            if (newFood.x === snake[i].x && newFood.y === snake[i].y) {
                isOnSnake = true;
                break;
            }
        }
    } while (isOnSnake);

    food = newFood;
}

// ==================== 绘图函数 ====================

/**
 * 绘制整个游戏场景
 */
function drawGame() {
    // 清空画布
    clearCanvas();

    // 绘制背景网格
    drawGrid();

    // 绘制食物
    drawFood();

    // 绘制蛇
    drawSnake();

    // 如果暂停，显示暂停提示
    if (isPaused) {
        drawPauseMessage();
    }
}

/**
 * 清空画布
 */
function clearCanvas() {
    ctx.fillStyle = '#16213e';
    ctx.fillRect(0, 0, CONFIG.canvasWidth, CONFIG.canvasHeight);
}

/**
 * 绘制背景网格
 */
function drawGrid() {
    ctx.strokeStyle = 'rgba(78, 204, 163, 0.1)';
    ctx.lineWidth = 1;

    // 绘制垂直线
    for (let x = 0; x <= CONFIG.canvasWidth; x += CONFIG.gridSize) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, CONFIG.canvasHeight);
        ctx.stroke();
    }

    // 绘制水平线
    for (let y = 0; y <= CONFIG.canvasHeight; y += CONFIG.gridSize) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(CONFIG.canvasWidth, y);
        ctx.stroke();
    }
}

/**
 * 绘制蛇
 */
function drawSnake() {
    const size = CONFIG.gridSize;
    const padding = 1; // 方块之间的间距

    // 绘制蛇头（不同颜色）
    ctx.fillStyle = '#4ecca3';
    ctx.fillRect(
        snake[0].x * size + padding,
        snake[0].y * size + padding,
        size - padding * 2,
        size - padding * 2
    );

    // 绘制蛇身
    ctx.fillStyle = '#45b393';
    for (let i = 1; i < snake.length; i++) {
        ctx.fillRect(
            snake[i].x * size + padding,
            snake[i].y * size + padding,
            size - padding * 2,
            size - padding * 2
        );
    }
}

/**
 * 绘制食物
 */
function drawFood() {
    const size = CONFIG.gridSize;
    const padding = 1;

    ctx.fillStyle = '#ff6b6b';
    ctx.fillRect(
        food.x * size + padding,
        food.y * size + padding,
        size - padding * 2,
        size - padding * 2
    );
}

/**
 * 绘制暂停提示
 */
function drawPauseMessage() {
    ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
    ctx.fillRect(0, 0, CONFIG.canvasWidth, CONFIG.canvasHeight);

    ctx.fillStyle = '#f8b500';
    ctx.font = '30px Courier New';
    ctx.textAlign = 'center';
    ctx.fillText('游戏暂停', CONFIG.canvasWidth / 2, CONFIG.canvasHeight / 2);
    ctx.font = '16px Courier New';
    ctx.fillText('按空格键继续', CONFIG.canvasWidth / 2, CONFIG.canvasHeight / 2 + 30);
}

// ==================== UI 更新函数 ====================

/**
 * 更新分数显示
 */
function updateScoreDisplay() {
    scoreElement.textContent = score;
}

/**
 * 显示游戏结束界面
 */
function showGameOver() {
    finalScoreElement.textContent = score;
    gameOverElement.classList.remove('hidden');
}

/**
 * 隐藏游戏结束界面
 */
function hideGameOver() {
    gameOverElement.classList.add('hidden');
}
