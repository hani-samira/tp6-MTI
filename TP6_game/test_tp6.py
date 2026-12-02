"""Tests pytest du TP6: py -m pytest test_tp6.py

Les tests du workshop et des patterns (Strategy / Observer / Adapter) n'ont pas besoin de pygame.
Les tests du plateau (GameBoardTP6) sont ignores automatiquement si pygame n'est pas installe.
"""
import math
import random

import pytest

from tp5.singleton import PlayerManager, SingletonMeta
from tp6.ally import Controls, MonsterPlayerAdapter
from tp6.events import (AmmoObserver, InfoPanelObserver, Observer, ShotEvent, ShotSubject)
from tp6.shooting import (BurstFire, CircularFire, RapidFire, ShootingContext, ShootingStrategy,
                          SingleShot)
from workshop6 import part1_adapter as w1
from workshop6 import part2_facade as w2
from workshop6 import part3_proxy as w3
from workshop6 import part4_strategy as w4
from workshop6 import part5_observer as w5
from workshop6 import part6_tourist_agency as w6


# ======================================================================
# Strategy: modes de tir
# ======================================================================
def test_single_and_burst_and_circular_volleys():
    assert SingleShot().volley(0.5) == [(0, 0.5)]
    burst = BurstFire(count=3, gap=5).volley(1.0)
    assert [s.delay for s in burst] == [0, 5, 10] and all(s.angle == 1.0 for s in burst)
    circle = CircularFire(count=12).volley(0.0)
    assert len(circle) == 12
    assert circle[3].angle == pytest.approx(math.pi / 2)


def test_rapid_fire_is_faster_and_spread_is_bounded():
    rapid = RapidFire(spread=0.05, rng=random.Random(1))
    assert rapid.cooldown_mult < SingleShot.cooldown_mult
    for _ in range(50):
        (shot,) = rapid.volley(1.0)
        assert abs(shot.angle - 1.0) <= 0.05


def test_context_switches_strategy_at_runtime():
    ctx = ShootingContext()
    assert isinstance(ctx.strategy, SingleShot)
    assert isinstance(ctx.cycle(), BurstFire)
    ctx.cycle(-1)
    assert isinstance(ctx.strategy, SingleShot)
    for _ in range(len(ctx.strategies)):
        ctx.cycle()
    assert isinstance(ctx.strategy, SingleShot)             # tour complet


def test_new_strategy_without_touching_context():             # OCP
    class DoubleShot(ShootingStrategy):
        name = "Double"

        def volley(self, angle):
            return [(0, angle - 0.1), (0, angle + 0.1)]

    ctx = ShootingContext()
    ctx.set_strategy(DoubleShot())
    assert len(ctx.volley(0.0)) == 2


# ======================================================================
# Observer: evenements de tir
# ======================================================================
def make_event(shooter="P1", weapon="Bullet", mode="Single shot", bullets=1):
    return ShotEvent(shooter, weapon, mode, bullets, 10.0, 20.0, 0.0, (255, 0, 0), "shoot")


def test_subject_notifies_all_observers_and_detach():
    class Recorder(Observer):
        def __init__(self):
            self.events = []

        def update(self, event):
            self.events.append(event)

    s, a, b = ShotSubject(), Recorder(), Recorder()
    s.attach(a)
    s.attach(b)
    s.attach(a)                                              # pas de doublon
    s.shot_fired(make_event())
    s.detach(b)
    s.shot_fired(make_event())
    assert len(a.events) == 2 and len(b.events) == 1 and len(s.observers) == 1


def test_ammo_and_info_panel_observers():
    s, ammo, info = ShotSubject(), AmmoObserver(), InfoPanelObserver(max_lines=2)
    s.attach(ammo)
    s.attach(info)
    s.shot_fired(make_event(bullets=3, mode="Burst fire"))
    s.shot_fired(make_event(weapon="Rocket", bullets=1))
    s.shot_fired(make_event(bullets=12, mode="Circular fire"))
    assert ammo.shots == 3 and ammo.bullets == 16
    assert ammo.by_weapon["Bullet"] == 15 and ammo.favorite_weapon == "Bullet"
    assert len(info.lines) == 2 and "x12" in info.lines[-1]


# ======================================================================
# Adapter: Monster -> joueur
# ======================================================================
KEYS = Controls(left=1, right=2, up=3, down=4, fire=5)


def pressed(*codes):
    return {k: (k in codes) for k in range(10)}


def make_adapter():
    from tp5.monsters import RobotMonster
    return MonsterPlayerAdapter(RobotMonster(100, 100), KEYS)


def test_adapter_moves_the_wrapped_monster():
    a = make_adapter()
    m = a.monster
    a.handle_input(pressed(KEYS.right))
    assert m.x == pytest.approx(100 + a.speed) and m.y == 100 and a.facing_right
    a.handle_input(pressed(KEYS.left, KEYS.up))
    assert m.x < 100 + a.speed and m.y < 100 and a.moving
    assert a.center == (a.x + a.SIZE / 2, a.y + a.SIZE / 2)


def test_adapter_stays_in_screen():
    a = make_adapter()
    a.x = a.y = 0
    a.handle_input(pressed(KEYS.left, KEYS.up))
    assert (a.x, a.y) == (0, 0)


def test_adapter_fire_key_and_damage_with_invincibility():
    a = make_adapter()
    assert a.wants_fire(pressed(KEYS.fire)) and not a.wants_fire(pressed())
    hp = a.health.hp
    assert a.hurt(10) and a.health.hp == hp - 10
    assert not a.hurt(10) and a.health.hp == hp - 10          # iframes
    for _ in range(30):
        a.tick()
    assert a.hurt(10) and a.health.hp == hp - 20
    a.heal(1000)
    assert a.health.hp == a.health.max_hp


def test_adapter_does_not_modify_monster_class():
    from homework_monsters import WalkingMonster
    from tp5.monsters import RobotMonster
    assert not hasattr(RobotMonster, "handle_input") and not hasattr(WalkingMonster, "wants_fire")


# ======================================================================
# Plateau (necessite pygame)
# ======================================================================
@pytest.fixture(autouse=True)
def fresh_manager():
    SingletonMeta._instances.pop(PlayerManager, None)
    yield
    SingletonMeta._instances.pop(PlayerManager, None)


class FakeAudio:
    def __init__(self):
        self.played = []

    def play(self, name):
        self.played.append(name)


@pytest.fixture
def board():
    pytest.importorskip("pygame")
    from tp4.progression import PlayerStats
    from tp4.save import SaveData
    from tp6.board import GameBoardTP6
    data = SaveData()
    stats = PlayerStats(data)
    stats.reset_run()
    b = GameBoardTP6(data, stats, FakeAudio())
    b.ally_controls = KEYS
    return b


def test_board_fire_uses_strategy_and_publishes_event(board):
    assert board.fire() and len(board.bullets) == 1
    assert board.ammo.shots == 1 and board.ammo.bullets == 1
    assert "shoot" in board.audio.played                       # SoundObserver a reagi
    board.player.cooldown = 0
    board.shooting.set_strategy(board.shooting.strategies[3])  # circulaire
    board.fire()
    assert len(board.bullets) == 1 + 12 and board.ammo.bullets == 13


def test_board_burst_releases_projectiles_over_time(board):
    board.shooting.set_strategy(board.shooting.strategies[1])  # rafale
    board.fire()
    assert len(board.bullets) == 1 and len(board.pending) == 2
    for _ in range(12):
        board.update()
    assert board.pending == [] and board.ammo.bullets == 3


def test_board_cooldown_depends_on_strategy(board):
    board.fire()
    single = board.player.cooldown
    board.player.cooldown = 0
    board.cycle_shooting(2)                                    # tir rapide
    board.fire()
    assert board.player.cooldown < single


def test_board_ally_recruit_and_dismiss(board):
    ally = board.recruit_ally()
    assert ally is not None and board.ally is ally
    assert PlayerManager().players == [board.player, ally]
    assert board.recruit_ally() is None                        # un seul allie
    assert board.fire_ally() and board.ammo.shots == 1
    assert board.info.lines[-1].startswith("P2")
    board.toggle_ally()
    assert board.ally is None and PlayerManager().players == [board.player]
    assert PlayerManager().max_players == 1                    # retour au mode solo


def test_board_ally_dies_and_is_removed(board):
    ally = board.recruit_ally()
    ally.health.take_damage(10_000)
    board.update()
    assert board.ally is None and PlayerManager().max_players == 1


def test_board_new_game_is_solo_again(board):
    board.recruit_ally()
    board.reset()
    assert board.ally is None and PlayerManager().max_players == 1
    assert PlayerManager().main is board.player
