"""AppTP6: meme application que le TP5, avec le plateau, le rendu et l'ecran de jeu du TP6."""
import pygame

from tp4.progression import PlayerStats
from tp4.screens import GameScreen
from tp5.app import AppTP5
from tp6.board import GameBoardTP6
from tp6.render import GameRendererTP6


class GameScreenTP6(GameScreen):
    """GameScreen + TAB (mode de tir) + F2 (monstre allie) + commandes du joueur 2."""

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                self.board.cycle_shooting(1)
                self.app.audio.play("coin")
                return
            if event.key == pygame.K_F2:
                self.board.toggle_ally()
                self.app.audio.play("powerup")
                return
        super().handle_event(event)

    def update(self):
        b = self.board
        if b.state == "PLAYING" and b.ally is not None:
            keys = pygame.key.get_pressed()
            b.ally.handle_input(keys)
            if b.ally.wants_fire(keys):
                b.fire_ally()
        super().update()


class AppTP6(AppTP5):
    def __init__(self):
        super().__init__()
        pygame.display.set_caption("2D Shooting Game - TP6 (Strategy, Observer, Adapter)")
        self.renderer = GameRendererTP6(self.assets)

    def start_new_game(self):
        stats = PlayerStats(self.data)
        stats.reset_run()
        self.reset_stack(GameScreenTP6(self, GameBoardTP6(self.data, stats, self.audio)))

    def continue_game(self):
        if self.data.has_run:
            stats = PlayerStats(self.data)
            self.reset_stack(GameScreenTP6(self, GameBoardTP6(self.data, stats, self.audio, resume=True)))
