"""OBSERVER: reagir a un evenement de tir (devoir W6, exigence 2).

Meme schema que le livre (workshop6/part5_observer.py): un Subject garde la liste de ses
Observers et les previent (attach / detach / notify). Le board ne connait PLUS le son ni les
particules du tir : il publie seulement un ShotEvent. Chaque composant s'abonne :

    SoundObserver      -> le systeme de son joue le son de l'arme
    MuzzleFlashObserver-> le systeme de particules dessine l'eclair du canon
    AmmoObserver       -> le systeme de munitions compte les tirs
    InfoPanelObserver  -> le panneau d'information garde les dernieres lignes

Ce module n'utilise pas pygame (testable sans fenetre).
"""
from collections import Counter, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class ShotEvent:
    shooter: str          # "P1" / "P2"
    weapon: str           # nom de l'arme
    mode: str             # nom de la strategie de tir
    bullets: int          # nombre de projectiles de la salve
    x: float
    y: float
    angle: float
    color: tuple
    sound: str


class Subject:
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event):
        for observer in list(self._observers):
            observer.update(event)

    @property
    def observers(self):
        return tuple(self._observers)


class ShotSubject(Subject):
    """Subject concret : publie les evenements de tir."""

    def shot_fired(self, event):
        self.notify(event)


class Observer:
    def update(self, event):
        pass


class SoundObserver(Observer):
    def __init__(self, audio):
        self.audio = audio

    def update(self, event):
        self.audio.play(event.sound)


class MuzzleFlashObserver(Observer):
    def __init__(self, particles):
        self.particles = particles

    def update(self, event):
        self.particles.emit_muzzle(event.x, event.y, event.angle, event.color)


class AmmoObserver(Observer):
    """Systeme de munitions (compteurs). Il ne bloque pas le tir : il informe."""

    def __init__(self):
        self.shots = 0
        self.bullets = 0
        self.by_weapon = Counter()

    def update(self, event):
        self.shots += 1
        self.bullets += event.bullets
        self.by_weapon[event.weapon] += event.bullets

    @property
    def favorite_weapon(self):
        return self.by_weapon.most_common(1)[0][0] if self.by_weapon else "-"


class InfoPanelObserver(Observer):
    """Panneau d'information : les dernieres lignes affichees dans le HUD."""

    def __init__(self, max_lines=3):
        self.lines = deque(maxlen=max_lines)

    def update(self, event):
        self.lines.append(f"{event.shooter} {event.weapon} - {event.mode} x{event.bullets}")
