# analysis_renderer.py
import pygame
from settings import *

COULEUR_EXPL = (255, 215, 0)

class AnalysisRenderer:
    def __init__(self, screen, font, title_font):
        self.screen = screen
        self.font = font
        self.title_font = title_font

    def draw_grid(self, grille, start_x, start_y, cell_size=20, piece_positions=None):
        piece_pos_set = set((x, y) for x, y in piece_positions) if piece_positions else set()

        for y in range(LIGN):
            for x in range(COLL):
                color = grille[y][x]
                rect = (start_x + x * cell_size, start_y + y * cell_size, cell_size, cell_size)

                if color != GRILLE_BG:
                    pygame.draw.rect(self.screen, color, rect)
                    if (x, y) in piece_pos_set:
                        pygame.draw.rect(self.screen, BLANC, rect, 3)
                    else:
                        pygame.draw.rect(self.screen, GRIS, rect, 1)
                else:
                    pygame.draw.rect(self.screen, GRIS, rect, 1)

    def afficher(self, res, index_actuel, total, profondeur):
        self.screen.fill(NOIR)

        if not res:
            label = self.title_font.render("Aucun coup à analyser", True, BLANC)
            self.screen.blit(label, label.get_rect(center=(LARG//2, HAUT//2)))
            return

        #affiche la profondeur utilisee dans le titre
        titre = self.title_font.render(f"Analyse (P{profondeur}) - Coup {res['num'] + 1}", True, BLANC)
        self.screen.blit(titre, (20, 10))

        # Placement des grilles
        cell_size = 20
        start_y, gap, left_x = 60, 20, 20
        grid_width = COLL * cell_size
        right_x = left_x + grid_width + gap

        self.screen.blit(self.font.render("Votre coup", True, BLANC), (left_x, start_y))
        self.screen.blit(self.font.render("Meilleur coup (IA)", True, BLANC), (right_x, start_y))
        
        self.draw_grid(res['grille_humain'], left_x, start_y + 30, cell_size, res['positions_humain'])
        self.draw_grid(res['grille_ai'], right_x, start_y + 30, cell_size, res['positions_ia'])

        #coordonnee X pour les textes (a droite de la 2eme grille)
        info_x, info_y = right_x + grid_width + 30, start_y + 30

        #infos joueur
        self.screen.blit(self.font.render("--- Votre action ---", True, GRIS), (info_x, info_y))
        self.screen.blit(self.font.render(f"Pos: x={res['x_humain']}, Rot: {res['rot_humain']}", True, BLANC), (info_x, info_y + 30))
        self.screen.blit(self.font.render(f"Score: {res['score_humain']:.1f}", True, BLANC), (info_x, info_y + 55))

        #infos IA
        self.screen.blit(self.font.render("--- Choix de l'IA ---", True, GRIS), (info_x, info_y + 110))
        texte_ia = f"Pos: x={res['x_ai']}, Rot: {res['rot_ai']}" if res['x_ai'] is not None else "Pas de coup valide"
        self.screen.blit(self.font.render(texte_ia, True, BLANC), (info_x, info_y + 140))
        score_ia = f"Score: {res['score_ai']:.1f}" if res['score_ai'] is not None else "N/A"
        self.screen.blit(self.font.render(score_ia, True, BLANC), (info_x, info_y + 165))

        #explication
        delta_color = ROUGE if res['delta'] > 0 else BLANC
        self.screen.blit(self.font.render(f"Écart (IA - Vous): {res['delta']:.1f}", True, delta_color), (info_x, info_y + 240))
        self.screen.blit(self.font.render("Analyse de l'algo :", True, COULEUR_EXPL), (info_x, info_y + 280))

        y_offset = info_y + 310
        for phrase in res['explication'].split(" | "):
            self.screen.blit(self.font.render(f"- {phrase}", True, COULEUR_EXPL), (info_x, y_offset))
            y_offset += 25

        # Barre de navigation basse
        nav_y = HAUT - 40
        label_index = self.font.render(f"{index_actuel + 1}/{total}", True, BLANC)
        self.screen.blit(label_index, (left_x + grid_width + (gap // 2) - (label_index.get_width() // 2), nav_y - 30))
        
        label_instr = self.font.render("Flèches: Naviguer | ESC: Menu", True, GRIS)
        self.screen.blit(label_instr, (left_x + grid_width + (gap // 2) - (label_instr.get_width() // 2), nav_y))