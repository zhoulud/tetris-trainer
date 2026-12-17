# states.py
import pygame
from settings import *
from game_logic import TetrisGame
from ai_genetic import GeneticAlgorithm
from analysis_manager import AnalysisManager
from states import ETAT_MENU, ETAT_JEU, ETAT_GAME_OVER, ETAT_AI_PLAY, ETAT_ANALYSE

class MainApp:
    #initialise pygame et les variables globales
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((LARG, HAUT))
        pygame.display.set_caption("Projet Tetris M1 - IA & Optimisation")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 20)
        self.title_font = pygame.font.SysFont('Arial', 40, bold=True)
        self.small_font = pygame.font.SysFont('Arial', 15)
        self.etat = ETAT_MENU
        self.jeu = None
        self.ai = GeneticAlgorithm()
        self.best_weights = None
        self.analysis_manager = AnalysisManager(self.ai, self.screen, self.font, self.title_font)

        #configure les chronometres pour la chute et l'ia
        self.FALL_EVENT = pygame.USEREVENT + 1
        pygame.time.set_timer(self.FALL_EVENT, 500)
        self.AI_EVENT = pygame.USEREVENT + 2
        pygame.time.set_timer(self.AI_EVENT, 50)
        pygame.key.set_repeat(200, 50)
        
        #attribut gerant la strategie de recherche choisie
        self.ia_profondeur = 2

    #affiche du texte centre a l'ecran
    def draw_text_centered(self, text, font, color, y_offset=0):
        label = font.render(text, True, color)
        rect = label.get_rect(center=(LARG // 2, HAUT // 2 + y_offset))
        self.screen.blit(label, rect)

    #dessine un bouton cliquable
    def draw_button(self, text, rect_tuple):
        mx, my = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()[0]
        x, y, w, h = rect_tuple
        rect = pygame.Rect(x, y, w, h)
        #change la couleur si la souris survole le bouton
        color = BOUTTON_HOVER_COULEUR if rect.collidepoint((mx, my)) else BOUTTON_COULEUR
        pygame.draw.rect(self.screen, color, rect)
        label = self.font.render(text, True, TEXT_COULEUR)
        label_rect = label.get_rect(center=rect.center)
        self.screen.blit(label, label_rect)
        #verifie si on clique sur la zone du bouton
        if rect.collidepoint((mx, my)) and click:
            return True
        return False

    #lance une nouvelle partie classique
    def start_game(self):
        self.jeu = TetrisGame()
        self.etat = ETAT_JEU

    #lance une partie jouee par l'ia
    def lancer_demo_ia(self):
        self.jeu = TetrisGame()
        self.etat = ETAT_AI_PLAY
        weights = self.ai.charger("ai_save.json")
        #utilise les poids sauvegardes sinon charge ceux par defaut
        if weights:
            self.best_weights = weights
        else:
            print("Aucune sauvegarde trouvée, utilisation de poids par défaut.")
            self.best_weights = {
                'hauteur_agregee': -0.05,
                'lignes_completes': 0.35,
                'trous': -0.35,
                'rugosite': -0.05,
                'transitions_lignes': -0.08,
                'transitions_colonnes': -0.08,
                'puits': -0.04
            }

    #compare les coups du joueur avec ceux de l'ia selon la strategie choisie
    def analyser_partie(self):
        self.analysis_manager.best_weights = self.best_weights
        self.analysis_manager.analyser_partie(self.jeu, self.ia_profondeur)
        self.etat = ETAT_ANALYSE

    #dessine la grille de jeu standard
    def draw_game_grid(self):
        #parcourt chaque case pour la peindre
        for y in range(LIGN):
            for x in range(COLL):
                color = self.jeu.grille[y][x]
                if color != GRILLE_BG:
                    pygame.draw.rect(self.screen, color,
                                     (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(self.screen, GRIS,
                                 (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

        if not self.jeu.game_over:
            #affiche l'ombre de la piece en mode manuel
            if self.etat == ETAT_JEU:
                ghost_positions = self.jeu.obtenir_position_fantome()
                #assombrit la couleur pour le fantome
                ghost_color = tuple(c // 3 for c in self.jeu.current_piece.color)
                for x, y in ghost_positions:
                    if y >= 0:
                        pygame.draw.rect(self.screen, ghost_color,
                                         (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                        pygame.draw.rect(self.screen, self.jeu.current_piece.color,
                                         (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 2)

            #dessine la piece en cours
            for x, y in self.jeu.current_piece.get_blocks_absolute_positions():
                if y >= 0:
                    pygame.draw.rect(self.screen, self.jeu.current_piece.color,
                                     (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    #affiche la barre laterale avec le score
    def draw_sidebar(self):
        pygame.draw.rect(self.screen, NOIR, (COLL * CELL_SIZE, 0, 200, HAUT))
        label_score = self.font.render(f"Score: {self.jeu.score}", True, BLANC)
        self.screen.blit(label_score, (COLL * CELL_SIZE + 20, 30))
        label_next = self.font.render("Suivant:", True, BLANC)
        self.screen.blit(label_next, (COLL * CELL_SIZE + 20, 100))
        #calcule la position de la piece suivante
        preview_x = COLL * CELL_SIZE + 30
        preview_y = 150
        for bx, by in self.jeu.next_piece.blocks:
            rect = (preview_x + bx * CELL_SIZE,
                    preview_y + by * CELL_SIZE,
                    CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.screen, self.jeu.next_piece.color, rect)
            pygame.draw.rect(self.screen, NOIR, rect, 1)