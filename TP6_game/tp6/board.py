"""GameBoardTP6: GameBoardTP5 + Strategy (tir), Observer (evenements de tir), Adapter (2e joueur).

Ce qui change par rapport au TP5 (rien d'autre n'est modifie) :
  - fire() ne code plus "un seul projectile + son + particules" : il demande les projectiles a la
    STRATEGIE de tir, puis PUBLIE un ShotEvent (Observer) au lieu d'appeler audio/particules.
  - le 2e joueur est un Monster adapte (MonsterPlayerAdapter) qui tire avec la meme logique.
"""
import math

import pygame

from tp4.entities import Projectile
from tp4.weapons import get_weapon
from tp5.board import GameBoardTP5
from tp5.monsters import RobotMonster
from tp5.singleton import PlayerManager
from tp6.ally import MonsterPlayerAdapter, default_p2_controls
from tp6.events import (AmmoObserver, InfoPanelObserver, MuzzleFlashObserver, ShotEvent,
                        ShotSubject, SoundObserver)
from tp6.shooting import ShootingContext, SingleShot


def _enemy_rect(enemy):
    s = enemy.monster.SIZE
    return pygame.Rect(int(enemy.x), int(enemy.y), s, s)


class GameBoardTP6(GameBoardTP5):
    ALLY_MONSTER = RobotMonster          # monstre existant reutilise comme 2e joueur
    ALLY_HIT_FRAMES = 20

    def __init__(self, data, stats, audio, resume=False):
        # a creer avant super(): reset() les utilise
        self.shooting = ShootingContext()                       # STRATEGY (joueur 1)
        self.ally_shooting = ShootingContext([SingleShot()])    # STRATEGY (allie)
        self.shots = ShotSubject()                              # OBSERVER: le sujet
        self.ammo = AmmoObserver()
        self.info = InfoPanelObserver()
        self.ally_controls = None                               # defaut: I J K L + U
        self.ally = None
        self.pending = []
        super().__init__(data, stats, audio, resume)
        # les observateurs (apres super(): audio et particules existent)
        for observer in (SoundObserver(self.audio), MuzzleFlashObserver(self.particles),
                         self.ammo, self.info):
            self.shots.attach(observer)

    def reset(self):
        PlayerManager().set_max_players(1)       # mode solo tant qu'on n'a pas recrute d'allie
        self.ally, self.pending = None, []
        super().reset()

    # ------------------------------------------------------------------
    # STRATEGY: changer de mode de tir
    # ------------------------------------------------------------------
    @property
    def shooting_mode(self):
        return self.shooting.strategy

    def cycle_shooting(self, step=1):
        return self.shooting.cycle(step)

    # ------------------------------------------------------------------
    # Tir (remplace le fire() du TP4)
    # ------------------------------------------------------------------
    def fire(self, weapon=None):
        if self.state != "PLAYING" or self.player.cooldown > 0:
            return False
        return self._shoot(self.player, "P1", weapon or self.current_weapon, self.shooting.strategy)

    def fire_ally(self):
        a = self.ally
        if a is None or self.state != "PLAYING" or a.cooldown > 0:
            return False
        return self._shoot(a, a.label, get_weapon("Bullet"), self.ally_shooting.strategy)

    def _shoot(self, shooter, label, spec, strategy):
        sx, sy = shooter.center
        target = self.nearest_enemy(sx, sy)
        if target:
            dx, dy = target.cx - sx, target.cy - sy
        else:
            dx, dy = (1 if shooter.facing_right else -1), 0
        angle = math.atan2(dy, dx)
        rate = self.stats.fire_rate_mult * (2 if "rapid_fire" in shooter.effects else 1)
        shooter.cooldown = max(2, int(spec.cooldown * strategy.cooldown_mult / rate))
        mult = shooter.damage_mult * strategy.damage_mult

        volley = strategy.volley(angle)
        for shot in volley:
            if shot.delay <= 0:
                self._launch(shooter, spec, shot.angle, mult)
            else:
                self.pending.append([shot.delay, shooter, spec, shot.angle, mult])

        # OBSERVER: on publie, les abonnes (son, particules, munitions, panneau) reagissent
        self.shots.shot_fired(ShotEvent(
            shooter=label, weapon=spec.name, mode=strategy.name, bullets=len(volley),
            x=sx + math.cos(angle) * 22, y=sy + math.sin(angle) * 22, angle=angle,
            color=spec.color, sound=spec.sound))
        return True

    def _launch(self, shooter, spec, angle, mult):
        px, py = shooter.center
        c, s = math.cos(angle), math.sin(angle)
        self.bullets.append(Projectile(px + c * 22, py + s * 22, c * spec.speed, s * spec.speed,
                                       spec.make_shot_weapon(mult), spec))

    def _release_pending(self):
        """Projectiles d'une rafale qui attendent leur tour."""
        if self.state != "PLAYING":
            self.pending.clear()
            return
        waiting = []
        for entry in self.pending:
            entry[0] -= 1
            if entry[0] > 0:
                waiting.append(entry)
            elif getattr(entry[1], "alive", True):
                self._launch(entry[1], entry[2], entry[3], entry[4])
        self.pending = waiting

    # ------------------------------------------------------------------
    # ADAPTER: un monstre devient le 2e joueur
    # ------------------------------------------------------------------
    def toggle_ally(self):
        if self.ally is not None:
            self.dismiss_ally()
            return None
        return self.recruit_ally()

    def recruit_ally(self, monster=None):
        """Adapte un Monster existant en 2e joueur. Retourne l'adaptateur (ou None)."""
        if self.ally is not None or self.state == "GAME_OVER":
            return None
        px, py = self.player.center
        monster = monster or self.ALLY_MONSTER(px + 60, py)
        adapter = MonsterPlayerAdapter(monster, self.ally_controls or default_p2_controls())
        manager = PlayerManager()
        manager.set_max_players(2)               # Singleton "repense" du TP5: duo autorise
        if manager.register(adapter) is not adapter:
            manager.set_max_players(1)
            return None
        self.ally = adapter
        self.particles.add_ring(*adapter.center, 60, (80, 160, 255))
        return adapter

    def dismiss_ally(self):
        a, self.ally = self.ally, None
        if a is None:
            return
        manager = PlayerManager()
        if a in manager.players:
            manager.players.remove(a)
        manager.set_max_players(1)
        self.pending = [p for p in self.pending if p[1] is not a]
        self.particles.emit_explosion(*a.center, (80, 160, 255), 20, 3)

    def _update_ally(self):
        a = self.ally
        if a is None or self.state == "GAME_OVER":
            return
        a.tick()
        if self.state == "PLAYING":
            rect = a.rect
            for e in self.enemies:                       # contact monstre / allie
                if e.alive and rect.colliderect(_enemy_rect(e)) and a.hurt(e.contact_damage):
                    self.audio.play("hurt")
                    self.particles.emit_sparks(*a.center, (80, 160, 255), 4)
            for b in list(self.bullets):                 # tirs ennemis qui touchent l'allie
                if b.from_player:
                    continue
                if rect.inflate(b.radius * 2, b.radius * 2).collidepoint((int(b.x), int(b.y))):
                    self.bullets.remove(b)
                    if a.hurt(b.weapon.damage, self.ALLY_HIT_FRAMES):
                        self.audio.play("hurt")
                        self.particles.emit_sparks(b.x, b.y, b.spec.color)
        if not a.alive:
            self.dismiss_ally()

    # ------------------------------------------------------------------
    def update(self):
        self._release_pending()
        super().update()
        self._update_ally()
