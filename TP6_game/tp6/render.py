"""GameRendererTP6: dessine l'allie (monstre adapte) et le panneau d'information (Observer)."""
import pygame

from tp4.settings import HEIGHT, WIDTH
from tp5.render import GameRendererTP5

ALLY_COLOR = (80, 160, 255)


class GameRendererTP6(GameRendererTP5):
    def draw(self, surface, board, animate=True):
        super().draw(surface, board, animate)
        self._info_panel(surface, board)

    # le monde (surface "w") est dessine par GameRendererTP4.draw -> on complete _player()
    def _player(self, surf, board):
        super()._player(surf, board)
        if board.ally is not None:
            self._ally(surf, board.ally)

    def _ally(self, surf, ally):
        m = ally.monster
        rect = ally.rect
        if not (ally.iframes > 0 and (self.t // 3) % 2 == 0):          # clignote si touche
            sprite = self.assets.monsters.get(type(m))
            look = rect.centerx + (999 if ally.facing_right else -999)
            self._creature(surf, sprite, rect, ALLY_COLOR, 1.3, ally.moving, ally.facing_right,
                           0, look, 3.0)
        pygame.draw.circle(surf, ALLY_COLOR, rect.center, m.SIZE // 2 + 8, 2)
        self._bar(m).draw(surf, m)
        self._text(surf, f"{ally.label} {m.name}", (rect.centerx, rect.y - 24),
                   self.font_tiny, (170, 210, 255))

    def _info_panel(self, surf, board):
        x, y = 12, 104
        mode = board.shooting_mode
        self._text(surf, f"Fire mode [TAB]: {mode.name}", (x, y), self.font_tiny, (255, 220, 120), "left")
        ammo = board.ammo
        self._text(surf, f"Shots: {ammo.shots}   Bullets: {ammo.bullets}", (x, y + 18),
                   self.font_tiny, (200, 200, 220), "left")
        for i, line in enumerate(board.info.lines):
            self._text(surf, line, (x, y + 36 + i * 15), self.font_tiny, (150, 150, 175), "left")
        if board.ally is not None:
            hp = board.ally.health
            self._text(surf, f"P2 {board.ally.name}: {hp.hp}/{hp.max_hp}", (x, y + 90),
                       self.font_tiny, ALLY_COLOR, "left")
        self._text(surf, "TAB fire mode | F2 monster ally (IJKL move, U fire)",
                   (WIDTH - 12, HEIGHT - 40), self.font_tiny, (170, 170, 190), "right")
