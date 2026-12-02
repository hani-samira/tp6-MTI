"""ADAPTER: transformer un Monster en 2e joueur (devoir W6, exigence 3).

CIBLE      : ControllablePlayer = ce que le jeu attend d'un joueur (position, rect, vie, hurt(),
             tick(), handle_input(), ...).
ADAPTEE    : n'importe quel Monster de homework_monsters.py (x, y, SIZE, speed, health ...).
             La classe Monster n'est PAS modifiee.
ADAPTER    : MonsterPlayerAdapter expose l'interface joueur et delegue au monstre.
             Les touches du 2e joueur sont injectees (Controls), donc le monstre n'en sait rien.

Ce module n'importe pas pygame au chargement (testable sans fenetre).
"""
from abc import ABC, abstractmethod
from typing import NamedTuple

from tp4.settings import HEIGHT, WIDTH


class Controls(NamedTuple):
    left: int
    right: int
    up: int
    down: int
    fire: int


def default_p2_controls():
    """Joueur 2 : I J K L pour bouger, U pour tirer (le joueur 1 garde WASD/fleches + ESPACE)."""
    import pygame
    return Controls(pygame.K_j, pygame.K_l, pygame.K_i, pygame.K_k, pygame.K_u)


class ControllablePlayer(ABC):
    """Interface CIBLE: ce dont le plateau et le rendu ont besoin pour un joueur."""

    @abstractmethod
    def handle_input(self, keys):
        """Deplace le joueur selon les touches."""

    @abstractmethod
    def wants_fire(self, keys):
        """True si la touche de tir est pressee."""

    @abstractmethod
    def hurt(self, amount, iframes=30):
        """True si le joueur a vraiment ete touche."""

    @abstractmethod
    def tick(self):
        """Appele a chaque image (recharge, invincibilite)."""

    @property
    @abstractmethod
    def center(self):
        """(cx, cy)."""


class MonsterPlayerAdapter(ControllablePlayer):
    SPEED_SCALE = 2.6          # un monstre est lent (1-2 px/image): on le rend jouable

    def __init__(self, monster, controls, speed_scale=None):
        self.monster = monster                              # l'objet ADAPTE (inchange)
        self.controls = controls
        self.speed = monster.speed * (speed_scale or self.SPEED_SCALE)
        self.effects = {}                                   # pas de power-ups pour l'allie
        self.slow_timer = self.poison_timer = 0
        self.iframes = self.cooldown = 0
        self.moving = False
        self.facing_right = True
        self.damage_mult = 1.0
        self.label = "P2"

    # ---- delegation vers le monstre ----
    @property
    def x(self):
        return self.monster.x

    @x.setter
    def x(self, value):
        self.monster.x = value

    @property
    def y(self):
        return self.monster.y

    @y.setter
    def y(self, value):
        self.monster.y = value

    @property
    def SIZE(self):
        return self.monster.SIZE

    @property
    def health(self):
        return self.monster.health

    @property
    def name(self):
        return self.monster.name

    @property
    def alive(self):
        return self.monster.alive

    @property
    def shielded(self):
        return False

    @property
    def center(self):
        return self.x + self.SIZE / 2, self.y + self.SIZE / 2

    @property
    def rect(self):
        import pygame
        return pygame.Rect(int(self.x), int(self.y), self.SIZE, self.SIZE)

    # ---- interface joueur ----
    def handle_input(self, keys):
        c = self.controls
        dx = int(bool(keys[c.right])) - int(bool(keys[c.left]))
        dy = int(bool(keys[c.down])) - int(bool(keys[c.up]))
        speed = self.speed * (0.7071 if dx and dy else 1.0)
        self.x = max(0, min(WIDTH - self.SIZE, self.x + dx * speed))
        self.y = max(0, min(HEIGHT - self.SIZE, self.y + dy * speed))
        self.moving = bool(dx or dy)
        if dx:
            self.facing_right = dx > 0

    def wants_fire(self, keys):
        return bool(keys[self.controls.fire])

    def hurt(self, amount, iframes=30):
        if self.iframes > 0 or not self.alive:
            return False
        self.health.take_damage(amount)
        self.iframes = iframes
        return True

    def heal(self, amount):
        self.health.hp = min(self.health.max_hp, self.health.hp + amount)

    def tick(self):
        self.cooldown = max(0, self.cooldown - 1)
        self.iframes = max(0, self.iframes - 1)
