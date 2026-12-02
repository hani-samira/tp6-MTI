"""STRATEGY: changer la facon de tirer (devoir W6, exigence 1).

Le board (Context) ne sait pas COMMENT on tire : il demande a la strategie courante
    - volley(angle)      -> la liste des projectiles a lancer (delai en images, angle)
    - cooldown_mult      -> temps de recharge relatif a l'arme
    - damage_mult        -> degats relatifs de chaque projectile
Ajouter un mode de tir = ajouter une classe (OCP), le board ne change pas.
Ce module n'utilise pas pygame (testable sans fenetre).
"""
import math
import random
from abc import ABC, abstractmethod
from typing import NamedTuple


class Shot(NamedTuple):
    delay: int          # images a attendre avant de lancer ce projectile (0 = tout de suite)
    angle: float        # radians


class ShootingStrategy(ABC):
    name = ""
    cooldown_mult = 1.0
    damage_mult = 1.0

    @abstractmethod
    def volley(self, angle):
        """Liste de `Shot` pour un appui sur la detente, dans la direction `angle`."""


class SingleShot(ShootingStrategy):
    """Un coup a la fois (comportement du TP4/TP5)."""
    name = "Single shot"

    def volley(self, angle):
        return [Shot(0, angle)]


class BurstFire(ShootingStrategy):
    """Rafale : 3 projectiles a la suite, puis une pause plus longue."""
    name = "Burst fire"
    cooldown_mult = 2.2
    damage_mult = 0.8

    def __init__(self, count=3, gap=5):
        self.count, self.gap = count, gap

    def volley(self, angle):
        return [Shot(i * self.gap, angle) for i in range(self.count)]


class RapidFire(ShootingStrategy):
    """Tir rapide : cadence elevee, projectiles plus faibles, legere dispersion."""
    name = "Rapid fire"
    cooldown_mult = 0.35
    damage_mult = 0.6

    def __init__(self, spread=0.06, rng=None):
        self.spread = spread
        self._rng = rng or random.Random()

    def volley(self, angle):
        return [Shot(0, angle + self._rng.uniform(-self.spread, self.spread))]


class CircularFire(ShootingStrategy):
    """Tir circulaire : des projectiles dans toutes les directions."""
    name = "Circular fire"
    cooldown_mult = 2.5
    damage_mult = 0.5

    def __init__(self, count=12):
        self.count = count

    def volley(self, angle):
        step = math.tau / self.count
        return [Shot(0, angle + i * step) for i in range(self.count)]


def default_strategies():
    return [SingleShot(), BurstFire(), RapidFire(), CircularFire()]


class ShootingContext:
    """Garde la strategie courante et permet d'en changer a l'execution."""

    def __init__(self, strategies=None):
        self.strategies = list(strategies or default_strategies())
        self.index = 0

    @property
    def strategy(self):
        return self.strategies[self.index]

    def set_strategy(self, strategy):
        if strategy not in self.strategies:
            self.strategies.append(strategy)
        self.index = self.strategies.index(strategy)

    def cycle(self, step=1):
        self.index = (self.index + step) % len(self.strategies)
        return self.strategy

    def volley(self, angle):
        return self.strategy.volley(angle)
