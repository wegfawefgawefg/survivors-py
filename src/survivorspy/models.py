from __future__ import annotations

import math
from dataclasses import dataclass, field

import pygame

from survivorspy.constants import BLUE, BROWN, GREEN, HEIGHT, PURPLE, RED, WIDTH, YELLOW


@dataclass
class Player:
    x: float
    y: float
    size: int = 10
    speed: int = 3
    hp: int = 100
    xp: float = 0.0
    level: int = 1
    xp_to_next_level: int = 10
    passives: list[str] = field(default_factory=list)

    def move(self, dx: int, dy: int) -> None:
        self.x = max(self.size, min(WIDTH - self.size, self.x + dx * self.speed))
        self.y = max(self.size, min(HEIGHT - self.size, self.y + dy * self.speed))

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.circle(screen, BLUE, (int(self.x), int(self.y)), self.size)


@dataclass
class Enemy:
    x: float
    y: float
    enemy_type: str
    hp_multiplier: float
    size: int = 10
    speed: float = 0.5

    def __post_init__(self) -> None:
        self.hp = 20 * self.hp_multiplier
        self.max_hp = 20 * self.hp_multiplier
        self.xp_value = 1 if self.enemy_type == "bat" else 2

    def move(self, player: Player) -> None:
        angle = math.atan2(player.y - self.y, player.x - self.x)
        self.x += math.cos(angle) * self.speed
        self.y += math.sin(angle) * self.speed

    def draw(self, screen: pygame.Surface) -> None:
        color = PURPLE if self.enemy_type == "bat" else BROWN
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)

        bar_width = 30
        bar_height = 4
        bar_x = int(self.x - bar_width / 2)
        bar_y = int(self.y - self.size - 10)
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(
            screen,
            GREEN,
            (bar_x, bar_y, int(bar_width * (self.hp / self.max_hp)), bar_height),
        )


@dataclass
class Attack:
    x: float
    y: float
    vx: float
    vy: float
    size: int
    damage: float
    attack_type: str
    persistent: bool = False

    def move(self) -> None:
        self.x += self.vx
        self.y += self.vy

    def draw(self, screen: pygame.Surface) -> None:
        color = YELLOW if self.attack_type != "hurtball" else (0, 0, 0)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)


@dataclass
class Explosion:
    x: float
    y: float
    radius: float = 0.0
    max_radius: float = 50.0
    damage: float = 5.0

    def update(self) -> None:
        self.radius += 2

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), int(self.radius), 2)
