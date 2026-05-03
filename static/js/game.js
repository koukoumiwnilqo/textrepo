// 游戏常量
const ROWS = 20;
const COLS = 10;
const BLOCK_SIZE = 24;
const PREVIEW_BLOCK_SIZE = 20;

// 7种经典方块定义
const SHAPES = [
    // I 型
    [
        [0, 0, 0, 0],
        [1, 1, 1, 1],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ],
    // O 型
    [
        [1, 1],
        [1, 1]
    ],
    // T 型
    [
        [0, 1, 0],
        [1, 1, 1],
        [0, 0, 0]
    ],
    // S 型
    [
        [0, 1, 1],
        [1, 1, 0],
        [0, 0, 0]
    ],
    // Z 型
    [
        [1, 1, 0],
        [0, 1, 1],
        [0, 0, 0]
    ],
    // J 型
    [
        [1, 0, 0],
        [1, 1, 1],
        [0, 0, 0]
    ],
    // L 型
    [
        [0, 0, 1],
        [1, 1, 1],
        [0, 0, 0]
    ]
];

// 方块颜色
const COLORS = [
    '#00ffff',   // I 型 - 青色
    '#ffff00',   // O 型 - 黄色
    '#aa00ff',   // T 型 - 紫色
    '#00ff00',   // S 型 - 绿色
    '#ff0000',   // Z 型 - 红色
    '#0000ff',   // J 型 - 蓝色
    '#ff8800'    // L 型 - 橙色
];

// 游戏状态
let canvas, ctx;
let previewCanvas, previewCtx;
let board;
let currentPiece;
let nextPiece;
let score;
let level;
let gameLoop;
let isGameOver;
let isPaused;
let lastDropTime;
let dropInterval;

// 方块类
class Piece {
    constructor(type) {
        this.type = type;
        this.shape = JSON.parse(JSON.stringify(SHAPES[type]));
        this.color = COLORS[type];
        this.x = Math.floor(COLS / 2) - Math.floor(this.shape[0].length / 2);
        this.y = 0;
    }

    // 旋转方块
    rotate() {
        const rows = this.shape.length;
        const cols = this.shape[0].length;
        const rotated = [];

        for (let i = 0; i < cols; i++) {
            rotated[i] = [];
            for (let j = rows - 1; j >= 0; j--) {
                rotated[i][rows - 1 - j] = this.shape[j][i];
            }
        }

        // 保存旋转前的形状
        const originalShape = this.shape;
        this.shape = rotated;

        // 检查旋转后是否碰撞，如果碰撞则尝试微调位置（墙踢）
        if (this.checkCollision()) {
            const originalX = this.x;
            
            this.x = originalX - 1;
            if (!this.checkCollision()) return;
            
            this.x = originalX + 1;
            if (!this.checkCollision()) return;
            
            this.x = originalX - 2;
            if (!this.checkCollision()) return;
            
            this.x = originalX + 2;
            if (!this.checkCollision()) return;
            
            this.x = originalX;
            this.shape = originalShape;
        }
    }

    // 检查碰撞
    checkCollision(offsetX = 0, offsetY = 0, shape = this.shape) {
        for (let y = 0; y < shape.length; y++) {
            for (let x = 0; x < shape[y].length; x++) {
                if (shape[y][x]) {
                    const newX = this.x + x + offsetX;
                    const newY = this.y + y + offsetY;
                    
                    if (newX < 0 || newX >= COLS || newY >= ROWS) {
                        return true;
                    }
                    
                    if (newY >= 0 && board[newY][newX]) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    // 移动方块
    move(dx, dy) {
        if (!this.checkCollision(dx, dy)) {
            this.x += dx;
            this.y += dy;
            return true;
        }
        return false;
    }

    // 绘制方块
    draw(context = ctx, blockSize = BLOCK_SIZE, offsetX = 0, offsetY = 0) {
        for (let y = 0; y < this.shape.length; y++) {
            for (let x = 0; x < this.shape[y].length; x++) {
                if (this.shape[y][x]) {
                    const drawX = (this.x + x + offsetX) * blockSize;
                    const drawY = (this.y + y + offsetY) * blockSize;
                    
                    // 绘制方块主体
                    context.fillStyle = this.color;
                    context.fillRect(drawX + 1, drawY + 1, blockSize - 2, blockSize - 2);
                    
                    // 绘制高光效果
                    context.fillStyle = 'rgba(255, 255, 255, 0.3)';
                    context.fillRect(drawX + 2, drawY + 2, blockSize - 8, blockSize - 8);
                    
                    // 绘制边框
                    context.strokeStyle = 'rgba(0, 0, 0, 0.5)';
                    context.lineWidth = 1;
                    context.strokeRect(drawX + 1, drawY + 1, blockSize - 2, blockSize - 2);
                }
            }
        }
    }

    // 在预览区绘制
    drawPreview() {
        const centerX = Math.floor((6 - this.shape[0].length) / 2);
        const centerY = Math.floor((6 - this.shape.length) / 2);
        
        for (let y = 0; y < this.shape.length; y++) {
            for (let x = 0; x < this.shape[y].length; x++) {
                if (this.shape[y][x]) {
                    const drawX = (centerX + x) * PREVIEW_BLOCK_SIZE;
                    const drawY = (centerY + y) * PREVIEW_BLOCK_SIZE;
                    
                    previewCtx.fillStyle = this.color;
                    previewCtx.fillRect(drawX + 1, drawY + 1, PREVIEW_BLOCK_SIZE - 2, PREVIEW_BLOCK_SIZE - 2);
                    
                    previewCtx.fillStyle = 'rgba(255, 255, 255, 0.3)';
                    previewCtx.fillRect(drawX + 2, drawY + 2, PREVIEW_BLOCK_SIZE - 8, PREVIEW_BLOCK_SIZE - 8);
                    
                    previewCtx.strokeStyle = 'rgba(0, 0, 0, 0.5)';
                    previewCtx.lineWidth = 1;
                    previewCtx.strokeRect(drawX + 1, drawY + 1, PREVIEW_BLOCK_SIZE - 2, PREVIEW_BLOCK_SIZE - 2);
                }
            }
        }
    }
}

// 初始化游戏
function initGame() {
    canvas = document.getElementById('gameBoard');
    ctx = canvas.getContext('2d');
    previewCanvas = document.getElementById('nextPiece');
    previewCtx = previewCanvas.getContext('2d');
    
    board = Array(ROWS).fill(null).map(() => Array(COLS).fill(0));
    score = 0;
    level = 1;
    isGameOver = false;
    isPaused = false;
    lastDropTime = 0;
    dropInterval = 1000;
    
    // 随机生成当前方块和下一个方块
    nextPiece = new Piece(Math.floor(Math.random() * SHAPES.length));
    spawnNewPiece();
    
    updateUI();
    draw();
}

// 生成新方块
function spawnNewPiece() {
    currentPiece = new Piece(nextPiece.type);
    nextPiece = new Piece(Math.floor(Math.random() * SHAPES.length));
    
    if (currentPiece.checkCollision()) {
        gameOver();
    }
}

// 绘制游戏板
function drawBoard() {
    for (let y = 0; y < ROWS; y++) {
        for (let x = 0; x < COLS; x++) {
            if (board[y][x]) {
                const drawX = x * BLOCK_SIZE;
                const drawY = y * BLOCK_SIZE;
                const color = COLORS[board[y][x] - 1];
                
                ctx.fillStyle = color;
                ctx.fillRect(drawX + 1, drawY + 1, BLOCK_SIZE - 2, BLOCK_SIZE - 2);
                
                ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
                ctx.fillRect(drawX + 2, drawY + 2, BLOCK_SIZE - 8, BLOCK_SIZE - 8);
                
                ctx.strokeStyle = 'rgba(0, 0, 0, 0.5)';
                ctx.lineWidth = 1;
                ctx.strokeRect(drawX + 1, drawY + 1, BLOCK_SIZE - 2, BLOCK_SIZE - 2);
            }
        }
    }
    
    // 绘制网格线
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)';
    ctx.lineWidth = 1;
    
    // 竖线
    for (let x = 0; x <= COLS; x++) {
        ctx.beginPath();
        ctx.moveTo(x * BLOCK_SIZE, 0);
        ctx.lineTo(x * BLOCK_SIZE, ROWS * BLOCK_SIZE);
        ctx.stroke();
    }
    
    // 横线
    for (let y = 0; y <= ROWS; y++) {
        ctx.beginPath();
        ctx.moveTo(0, y * BLOCK_SIZE);
        ctx.lineTo(COLS * BLOCK_SIZE, y * BLOCK_SIZE);
        ctx.stroke();
    }
}

// 绘制预览区
function drawPreview() {
    previewCtx.fillStyle = '#0a0a1a';
    previewCtx.fillRect(0, 0, previewCanvas.width, previewCanvas.height);
    
    if (nextPiece) {
        nextPiece.drawPreview();
    }
}

// 主绘制函数
function draw() {
    // 清空画布
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    drawBoard();
    
    if (currentPiece && !isGameOver) {
        currentPiece.draw();
    }
    
    drawPreview();
}

// 固定方块到游戏板
function lockPiece() {
    for (let y = 0; y < currentPiece.shape.length; y++) {
        for (let x = 0; x < currentPiece.shape[y].length; x++) {
            if (currentPiece.shape[y][x]) {
                const boardY = currentPiece.y + y;
                const boardX = currentPiece.x + x;
                
                if (boardY < 0) {
                    gameOver();
                    return;
                }
                
                board[boardY][boardX] = currentPiece.type + 1;
            }
        }
    }
    
    checkLines();
    spawnNewPiece();
}

// 检查并消除满行
function checkLines() {
    let linesCleared = 0;
    
    for (let y = ROWS - 1; y >= 0; y--) {
        if (board[y].every(cell => cell !== 0)) {
            board.splice(y, 1);
            board.unshift(Array(COLS).fill(0));
            linesCleared++;
        }
    }
    
    if (linesCleared > 0) {
        updateScore(linesCleared);
    }
}

// 更新分数和等级
function updateScore(lines) {
    const scoreTable = [0, 100, 300, 500, 800];
    score += scoreTable[lines] * level;
    
    const newLevel = Math.floor(score / 1000) + 1;
    if (newLevel > level) {
        level = newLevel;
        dropInterval = Math.max(100, 1000 - (level - 1) * 100);
    }
    
    updateUI();
}

// 更新UI显示
function updateUI() {
    document.getElementById('score').textContent = score;
    document.getElementById('level').textContent = level;
}

// 硬降（直接落地）
function hardDrop() {
    while (!currentPiece.checkCollision(0, 1)) {
        currentPiece.move(0, 1);
        score += 2;
    }
    lockPiece();
    updateUI();
}

// 游戏循环
function update(time) {
    if (isGameOver || isPaused) {
        gameLoop = requestAnimationFrame(update);
        return;
    }
    
    if (time - lastDropTime > dropInterval) {
        if (!currentPiece.move(0, 1)) {
            lockPiece();
        }
        lastDropTime = time;
    }
    
    draw();
    gameLoop = requestAnimationFrame(update);
}

// 游戏结束
function gameOver() {
    isGameOver = true;
    cancelAnimationFrame(gameLoop);
    
    document.getElementById('finalScore').textContent = score;
    document.getElementById('gameOver').classList.remove('hidden');
}

// 重新开始游戏
function restartGame() {
    document.getElementById('gameOver').classList.add('hidden');
    document.getElementById('pauseOverlay').classList.add('hidden');
    
    if (gameLoop) {
        cancelAnimationFrame(gameLoop);
    }
    
    initGame();
    lastDropTime = performance.now();
    gameLoop = requestAnimationFrame(update);
}

// 暂停/继续
function togglePause() {
    if (isGameOver) return;
    
    isPaused = !isPaused;
    
    if (isPaused) {
        document.getElementById('pauseOverlay').classList.remove('hidden');
    } else {
        document.getElementById('pauseOverlay').classList.add('hidden');
        lastDropTime = performance.now();
    }
}

// 键盘事件处理
function handleKeydown(e) {
    const gameKeys = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', ' '];
    if (gameKeys.includes(e.key)) {
        e.preventDefault();
    }
    
    if (isGameOver) {
        if (e.key === 'Enter' || e.key === ' ') {
            restartGame();
        }
        return;
    }
    
    if (e.key === 'p' || e.key === 'P') {
        togglePause();
        return;
    }
    
    if (isPaused) return;
    
    let moved = false;
    switch (e.key) {
        case 'ArrowLeft':
            moved = currentPiece.move(-1, 0);
            break;
        case 'ArrowRight':
            moved = currentPiece.move(1, 0);
            break;
        case 'ArrowUp':
            currentPiece.rotate();
            moved = true;
            break;
        case 'ArrowDown':
            if (currentPiece.move(0, 1)) {
                score += 1;
                updateUI();
                moved = true;
            }
            break;
        case ' ':
            hardDrop();
            moved = true;
            break;
    }
    
    if (moved) {
        draw();
    }
}

// 事件监听
document.addEventListener('DOMContentLoaded', function() {
    initGame();
    
    document.addEventListener('keydown', handleKeydown);
    
    document.getElementById('restartBtn').addEventListener('click', restartGame);
    document.getElementById('retryBtn').addEventListener('click', restartGame);
    
    // 启动游戏循环
    lastDropTime = performance.now();
    gameLoop = requestAnimationFrame(update);
});
