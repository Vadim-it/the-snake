"""Игра Змейка с использованием библиотеки Pygame."""
from random import choice, randint
from typing import Optional

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(
        self, body_color: Optional[tuple[int, int, int]] = None
    ) -> None:
        """Инициализирует позицию в центре и цвет объекта."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = body_color

    def draw_cell(
        self,
        position: tuple[int, int],
        color: tuple[int, int, int]
    ) -> None:
        """Отрисовывает одну ячейку на экране."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self) -> None:
        """Метод отрисовки, переопределяется в дочерних классах."""
        raise NotImplementedError("Метод должен быть переопределен")


class Apple(GameObject):
    """Класс для представления яблока."""

    def __init__(
        self, snake_positions: Optional[list[tuple[int, int]]] = None
    ) -> None:
        """Инициализирует яблоко и задает случайную позицию."""
        super().__init__(APPLE_COLOR)
        # Передаем позиции змейки прямо в конструктор
        self.randomize_position(snake_positions)

    def randomize_position(
        self, snake_positions: Optional[list[tuple[int, int]]] = None
    ) -> None:
        """Устанавливает случайную позицию яблока на сетке."""
        if snake_positions is None:
            snake_positions = []

        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            )
            # Яблоко не должно появляться на змейке
            if self.position not in snake_positions:
                break

    def draw(self) -> None:
        """Отрисовывает яблоко на экране."""
        self.draw_cell(self.position, self.body_color)


class Snake(GameObject):
    """Класс для представления змейки."""

    def __init__(self) -> None:
        """Инициализирует начальное состояние змейки."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def update_direction(self) -> None:
        """Обновляет текущее направление движения после нажатия."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self) -> tuple[int, int]:
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def move(self) -> None:
        """Обновляет позицию змейки и удаляет хвост, если нужно."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        # Вычисляем новую голову и применяем проход сквозь стены (%)
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        )

        # Добавляем новую голову в начало списка
        self.positions.insert(0, new_head)

        # Если змейка не выросла, удаляем хвост
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def reset(self) -> None:
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def draw(self) -> None:
        """Отрисовывает змейку и затирает след от хвоста."""
        for position in self.positions[:-1]:
            self.draw_cell(position, self.body_color)

        # Отрисовка головы змейки
        head_pos = self.get_head_position()
        self.draw_cell(head_pos, self.body_color)

        # Затирание последнего сегмента
        if self.last:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR)


def handle_keys(game_object: Snake) -> None:
    """Обрабатывает нажатия клавиш пользователем."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main() -> None:
    """Основной игровой цикл."""
    pygame.init()

    snake = Snake()
    # Передаем позиции змейки при создании яблока (исправление ревьюера)
    apple = Apple(snake.positions)

    while True:
        # ВАЖНО: clock.tick должен быть в самом начале
        clock.tick(SPEED)

        # 1. Сначала обрабатываем события
        handle_keys(snake)
        snake.update_direction()

        # 2. Движение
        snake.move()

        # Сохраняем позицию головы один раз (убрали лишний мусор)
        head_pos = snake.get_head_position()

        # 3. Логика поедания яблока
        if head_pos == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        # 4. Логика столкновения
        if head_pos in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        # 5. Отрисовка
        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw()
        snake.draw()

        # 6. Обновление экрана
        pygame.display.update()


if __name__ == '__main__':
    main()
