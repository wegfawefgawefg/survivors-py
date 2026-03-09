from __future__ import annotations

import math
import random

import pygame

from survivorspy.abilities import ATTACK_POOL
from survivorspy.constants import BLACK, HEIGHT, TITLE, WHITE, WIDTH, YELLOW
from survivorspy.models import Attack, Enemy, Explosion, Player


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.menu_font = pygame.font.Font(None, 36)

        self.player = Player(WIDTH // 2, HEIGHT // 2)
        self.enemies: list[Enemy] = []
        self.attacks: list[Attack] = []
        self.explosions: list[Explosion] = []
        self.game_time = 0
        self.hp_multiplier = 1.0
        self.player_attacks = [ATTACK_POOL[0]]
        self.level_up_choices: list[dict] = []
        self.selected_choice = 0
        self.running = True

    def spawn_enemy(self) -> Enemy:
        enemy_type = "bat" if random.random() < 0.5 else "dog"
        return Enemy(
            random.randint(0, WIDTH),
            random.randint(0, HEIGHT),
            enemy_type,
            self.hp_multiplier,
        )

    def create_explosion(self, x: float, y: float) -> None:
        self.explosions.append(Explosion(x, y))

    def trigger_chain_lightning(self, dead_enemy: Enemy) -> None:
        nearby_enemies = [
            enemy
            for enemy in self.enemies
            if enemy != dead_enemy and math.hypot(enemy.x - dead_enemy.x, enemy.y - dead_enemy.y) < 100
        ]
        if not nearby_enemies:
            return

        target = random.choice(nearby_enemies)
        target.hp -= 10
        if target.hp <= 0:
            self.handle_enemy_death(target)

    def handle_enemy_death(self, enemy: Enemy) -> None:
        self.player.xp += enemy.xp_value * 1.5 * self.hp_multiplier
        if "explosionOnKill" in self.player.passives:
            self.create_explosion(enemy.x, enemy.y)
        if "chainLightning" in self.player.passives:
            self.trigger_chain_lightning(enemy)
        if enemy in self.enemies:
            self.enemies.remove(enemy)

    def level_up(self) -> None:
        self.player.level += 1
        self.player.xp -= self.player.xp_to_next_level
        self.player.xp_to_next_level *= 2
        self.level_up_choices = random.sample(ATTACK_POOL, 3)
        self.selected_choice = 0

    def handle_level_up_input(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_UP:
            self.selected_choice = (self.selected_choice - 1) % len(self.level_up_choices)
        elif event.key == pygame.K_DOWN:
            self.selected_choice = (self.selected_choice + 1) % len(self.level_up_choices)
        elif event.key == pygame.K_SPACE:
            chosen = self.level_up_choices[self.selected_choice]
            if chosen.get("passive"):
                chosen["action"](self.player)
            else:
                self.player_attacks.append(chosen)
            self.level_up_choices = []

    def process_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and self.level_up_choices:
                self.handle_level_up_input(event)

    def move_player(self) -> None:
        keys = pygame.key.get_pressed()
        self.player.move(
            keys[pygame.K_RIGHT] - keys[pygame.K_LEFT],
            keys[pygame.K_DOWN] - keys[pygame.K_UP],
        )

    def update_scaling(self) -> None:
        self.game_time += 1
        if self.game_time % 900 == 0:
            self.hp_multiplier += 0.1

    def update_enemies(self) -> None:
        if random.random() < 0.03:
            self.enemies.append(self.spawn_enemy())

        for enemy in self.enemies:
            enemy.move(self.player)

    def create_attacks(self) -> None:
        for attack in self.player_attacks:
            if self.game_time % attack["cooldown"] == 0:
                attack["action"](self.player, self.attacks)

    def update_attacks(self) -> None:
        for attack in self.attacks[:]:
            attack.move()
            for enemy in self.enemies[:]:
                if math.hypot(attack.x - enemy.x, attack.y - enemy.y) < attack.size + enemy.size:
                    enemy.hp -= attack.damage
                    if enemy.hp <= 0:
                        self.handle_enemy_death(enemy)
                    if not attack.persistent and attack in self.attacks:
                        self.attacks.remove(attack)
                    break

            if attack not in self.attacks:
                continue

            if not attack.persistent and (
                attack.x < 0 or attack.x > WIDTH or attack.y < 0 or attack.y > HEIGHT
            ):
                self.attacks.remove(attack)

    def update_explosions(self) -> None:
        for explosion in self.explosions[:]:
            explosion.update()
            if explosion.radius >= explosion.max_radius:
                self.explosions.remove(explosion)
                continue

            for enemy in self.enemies[:]:
                if math.hypot(enemy.x - explosion.x, enemy.y - explosion.y) <= explosion.radius:
                    enemy.hp -= explosion.damage
                    if enemy.hp <= 0:
                        self.handle_enemy_death(enemy)

    def update(self) -> None:
        if self.level_up_choices:
            return

        self.move_player()
        self.update_scaling()
        self.update_enemies()
        self.create_attacks()
        self.update_attacks()
        self.update_explosions()

        if self.player.xp >= self.player.xp_to_next_level:
            self.level_up()

    def draw_ui(self) -> None:
        hp_text = self.font.render(f"HP: {self.player.hp}", True, BLACK)
        level_text = self.font.render(f"Level: {self.player.level}", True, BLACK)
        xp_text = self.font.render(
            f"XP: {int(self.player.xp)} / {self.player.xp_to_next_level}", True, BLACK
        )
        time_text = self.font.render(
            f"Time: {self.game_time // 3600:02d}:{(self.game_time % 3600) // 60:02d}",
            True,
            BLACK,
        )
        hp_mult_text = self.font.render(f"HP Multiplier: {self.hp_multiplier:.1f}x", True, BLACK)
        enemies_text = self.font.render(f"Enemies: {len(self.enemies)}", True, BLACK)

        self.screen.blit(hp_text, (10, 10))
        self.screen.blit(level_text, (10, 30))
        self.screen.blit(xp_text, (10, 50))
        self.screen.blit(time_text, (WIDTH - 150, 10))
        self.screen.blit(hp_mult_text, (WIDTH - 200, 30))
        self.screen.blit(enemies_text, (WIDTH - 150, 50))

        y_offset = 70
        for attack in self.player_attacks:
            attack_text = self.font.render(
                f"{attack['name']} ({self.player_attacks.count(attack)})",
                True,
                BLACK,
            )
            self.screen.blit(attack_text, (10, y_offset))
            y_offset += 20

        y_offset = 70
        for passive in self.player.passives:
            passive_text = self.font.render(passive, True, BLACK)
            self.screen.blit(passive_text, (200, y_offset))
            y_offset += 20

    def draw_level_up_menu(self) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        title = self.menu_font.render("Choose a new ability:", True, WHITE)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))

        for index, choice in enumerate(self.level_up_choices):
            color = YELLOW if index == self.selected_choice else WHITE
            text = self.menu_font.render(choice["name"], True, color)
            self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 50 + index * 40))

    def draw(self) -> None:
        self.screen.fill(WHITE)
        self.player.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)
        for attack in self.attacks:
            attack.draw(self.screen)
        for explosion in self.explosions:
            explosion.draw(self.screen)

        self.draw_ui()
        if self.level_up_choices:
            self.draw_level_up_menu()

        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.process_events()
            self.update()
            self.draw()
            self.clock.tick(60)

        pygame.quit()
