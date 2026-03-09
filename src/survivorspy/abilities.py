from __future__ import annotations

import random
from collections.abc import Callable

from survivorspy.models import Attack, Player

AttackAction = Callable[[Player, list[Attack]], None]
PassiveAction = Callable[[Player], None]


def spawn_hurtball(player: Player, attacks: list[Attack]) -> None:
    attacks.append(
        Attack(
            player.x,
            player.y,
            random.uniform(-1, 1) * 2,
            random.uniform(-1, 1) * 2,
            7,
            25,
            "hurtball",
        )
    )


def spawn_slowhurtball(player: Player, attacks: list[Attack]) -> None:
    attacks.append(
        Attack(
            player.x,
            player.y,
            random.uniform(-1, 1) * 3,
            random.uniform(-1, 1) * 3,
            15,
            0.2,
            "slowhurtball",
            True,
        )
    )


def add_cooldown_reduction(player: Player) -> None:
    player.passives.append("cooldownReduction")


def add_explosion_on_kill(player: Player) -> None:
    player.passives.append("explosionOnKill")


def add_chain_lightning(player: Player) -> None:
    player.passives.append("chainLightning")


ATTACK_POOL = [
    {
        "name": "hurtball",
        "cooldown": 45,
        "action": spawn_hurtball,
    },
    {
        "name": "slowhurtball",
        "cooldown": 120,
        "action": spawn_slowhurtball,
    },
    {
        "name": "cooldown reduction",
        "passive": True,
        "action": add_cooldown_reduction,
    },
    {
        "name": "explosion on kill",
        "passive": True,
        "action": add_explosion_on_kill,
    },
    {
        "name": "chain lightning",
        "passive": True,
        "action": add_chain_lightning,
    },
]
