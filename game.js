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
    canvasWidth: 400,
    canvasHeight: 400,
    gridSize: 20,
    gameSpeed: 150
};

const GRID_COLS = CONFIG.canvasWidth / CONFIG.gridSize;
const GRID_ROWS = CONFIG.canvasHeight / CONFIG.gridSize;

// ==================== 游戏状态变量 ====================
let canvas;
let ctx;
let scoreElement;
let gameOverElement;
let finalScoreElement;
let restartButton;

let snake = [];
let direction = 'RIGHT';
let nextDirection = 'RIGHT';
let food = { x: 0, y: 0 };
let score = 0;
let gameLoop = null;
let isGameRunning = false;
let isPaused = false;

// 方向映射表
const DIRECTION_MAP = {
    'UP': { x: 0, y: -1 },
    'DOWN': { x: 0, y: 1 },
    'LEFT': { x: -1, y: 0 },
    'RIGHT': { x: 1, y: 0 }
};

// 相反方向映射
const OPPOSITE_DIRECTION = {
    'UP': 'DOWN',
    'DOWN': 'UP',
    'LEFT': 'RIGHT',
    'RIGHT': 'LEFT'
};

// ==================== 初始化函数 ====================

window.onload = function() {
    initGameElements();
    initGameState();
    bindEventListeners();
    drawGame();
};

function initGameElements() {
    canvas = document.getElementById('gameCanvas');
    scoreElement = document.getElementById('score');
    gameOverElement = document.getElementById('gameOver');
    finalScoreElement = document.getElementById('finalScore');
    restartButton = document.getElementById('restartBtn');

    canvas.width = CONFIG.canvasWidth;
    canvas.height = CONFIG.canvasHeight;
    ctx = canvas.getContext('2d');
}

function initGameState() {
    const startX = Math.floor(GRID_COLS / 2);
    const startY = Math.floor(GRID_ROWS / 2);
    
    snake = [
        { x: startX, y: startY },
        { x: startX - 1, y: startY },
        { x: startX - 2, y: startY }
    ];

    direction = 'RIGHT';
    nextDirection = 'RIGHT';
    score = 0;
    isGameRunning = false;
    isPaused = false;

    updateScoreDisplay();
    generateFood();
    hideGameOver();
}

// ==================== 事件监听函数 ====================

function bindEventListeners() {
    document.addEventListener('keydown', handleKeyPress);
    restartButton.addEventListener('click', restartGame);
}

function handleKeyPress(event) {
    const key = event.key;
    
    switch(key) {
        case 'ArrowUp':
            event.preventDefault();
            if (OPPOSITE_DIRECTION[direction] !== 'UP') {
                nextDirection = 'UP';
            }
            if (!isGameRunning) startGame();
            break;
            
        case 'ArrowDown':
            event.preventDefault();
            if (OPPOSITE_DIRECTION[direction] !== 'DOWN') {
                nextDirection = 'DOWN';
            }
            if (!isGameRunning) startGame();
            break;
            
        case 'ArrowLeft':
            event.preventDefault();
            if (OPPOSITE_DIRECTION[direction] !== 'LEFT') {
                nextDirection = 'LEFT';
            }
            if (!isGameRunning) startGame();
            break;
            
        case 'ArrowRight':
            event.preventDefault();
            if (OPPOSITE_DIRECTION[direction] !== 'RIGHT') {
                nextDirection = 'RIGHT';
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

function startGame() {
    if (isGameRunning) return;
    
    isGameRunning = true;
    isPaused = false;
    gameLoop = setInterval(updateGame, CONFIG.gameSpeed);
}

function togglePause() {
    isPaused = !isPaused;
    drawGame();
}

function endGame() {
    isGameRunning = false;
    if (gameLoop) {
        clearInterval(gameLoop);
        gameLoop = null;
    }
    showGameOver();
}

function restartGame() {
    if (gameLoop) {
        clearInterval(gameLoop);
        gameLoop = null;
    }
    initGameState();
    drawGame();
}

// ==================== 游戏逻辑更新函数 ====================

function updateGame() {
    if (isPaused) return;

    // 更新方向
    direction = nextDirection;
    
    // 计算新蛇头
    const dir = DIRECTION_MAP[direction];
    const newHead = {
        x: snake[0].x + dir.x,
        y: snake[0].y + dir.y
    };

    // 检测碰撞（撞墙或撞自己）
    if (checkCollision(newHead)) {
        endGame();
        return;
    }

    // 添加新蛇头
    snake.unshift(newHead);

    // 检测是否吃到食物
    if (checkFoodCollision(newHead)) {
        // 吃到食物：加分，生成新食物，不移除蛇尾（蛇变长）
        score += 10;
        updateScoreDisplay();
        generateFood();
    } else {
        // 没吃到食物：移除蛇尾（保持长度不变）
        snake.pop();
    }

    // 重绘
    drawGame();
}

function checkCollision(head) {
    // 撞墙检测
    if (head.x < 0 || head.x >= GRID_COLS || head.y < 0 || head.y >= GRID_ROWS) {
        return true;
    }

    // 撞自己检测（不检查刚添加的头，因为还没画出来）
    for (let i = 0; i < snake.length; i++) {
        if (head.x === snake[i].x && head.y === snake[i].y) {
            return true;
        }
    }

    return false;
}

function checkFoodCollision(head) {
    return head.x === food.x && head.y === food.y;
}

// ==================== 食物生成函数 ====================

function generateFood() {
    let newFood;
    let isOnSnake;

    do {
        newFood = {
            x: Math.floor(Math.random() * GRID_COLS),
            y: Math.floor(Math.random() * GRID_ROWS)
        };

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

function drawGame() {
    // 清空画布
    ctx.fillStyle = '#16213e';
    ctx.fillRect(0, 0, CONFIG.canvasWidth, CONFIG.canvasHeight);

    // 绘制网格
    drawGrid();

    // 绘制食物
    drawFood();

    // 绘制蛇
    drawSnake();

    // 暂停提示
    if (isPaused) {
        drawPauseMessage();
    }
}

function drawGrid() {
    ctx.strokeStyle = 'rgba(78, 204, 163, 0.1)';
    ctx.lineWidth = 1;

    for (let x = 0; x <= CONFIG.canvasWidth; x += CONFIG.gridSize) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, CONFIG.canvasHeight);
        ctx.stroke();
    }

    for (let y = 0; y <= CONFIG.canvasHeight; y += CONFIG.gridSize) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(CONFIG.canvasWidth, y);
        ctx.stroke();
    }
}

function drawSnake() {
    const size = CONFIG.gridSize;
    const padding = 1;

    // 蛇头
    ctx.fillStyle = '#4ecca3';
    ctx.fillRect(
        snake[0].x * size + padding,
        snake[0].y * size + padding,
        size - padding * 2,
        size - padding * 2
    );

    // 蛇身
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

function updateScoreDisplay() {
    scoreElement.textContent = score;
}

function showGameOver() {
    finalScoreElement.textContent = score;
    gameOverElement.classList.remove('hidden');
}

function hideGameOver() {
    gameOverElement.classList.add('hidden');
}
