#logique principale du jeu tetris
import random
from settings import *
from tetromino import Tetromino

#classe gerant le moteur du jeu
class TetrisGame:
    #initialise une nouvelle partie
    def __init__(self):
        self.grille = [[GRILLE_BG] * COLL for _ in range(LIGN)]
        self.current_piece = self.get_new_piece()
        self.next_piece = self.get_new_piece()
        self.score = 0
        self.lig_nettoye = 0
        self.game_over = False
        self.his = []
        self.compteur_coup = 0

    #genere une nouvelle piece aleatoire
    def get_new_piece(self):
        forme_key = random.choice(list(FORMES.keys()))
        return Tetromino(forme_key)

    #verifie si un mouvement provoque une collision
    def verif_coll(self, dx=0, dy=0):
        for bx, by in self.current_piece.blocks:
            new_x = self.current_piece.x + bx + dx
            new_y = self.current_piece.y + by + dy
            if new_x < 0 or new_x >= COLL or new_y >= LIGN:
                return True
            if new_y >= 0 and self.grille[new_y][new_x] != GRILLE_BG:
                return True
        return False

    #deplace la piece si possible
    def move(self, dx, dy):
        if self.game_over:
            return False
        if not self.verif_coll(dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True
        return False

    #tente de tourner la piece
    def rot(self):
        if self.game_over:
            return
        self.current_piece.rot()
        if self.verif_coll():
            self.current_piece.undo_rot()

    #fige la piece actuelle dans la grille
    def lock_piece(self):
        for bx, by in self.current_piece.blocks:
            x, y = self.current_piece.x + bx, self.current_piece.y + by
            if y >= 0:
                self.grille[y][x] = self.current_piece.color
            else:
                self.game_over = True

        self.net_lign()

        self.current_piece = self.next_piece
        self.next_piece = self.get_new_piece()

        if self.verif_coll():
            self.game_over = True

    #supprime les lignes completes et met a jour le score
    def net_lign(self):
        new_grille = [row for row in self.grille if GRILLE_BG in row]
        lines_count = LIGN - len(new_grille)
        for _ in range(lines_count):
            new_grille.insert(0, [GRILLE_BG] * COLL)
        self.grille = new_grille
        if lines_count > 0:
            score_map = {1: 100, 2: 300, 3: 500, 4: 800}
            self.score += score_map.get(lines_count, 100 * lines_count)
            self.lig_nettoye += lines_count

    #met a jour l'etat du jeu a chaque tick
    def maj(self):
        if self.game_over:
            return False
        if not self.move(0, 1):
            self.enregistrer_coup_humain()
            self.lock_piece()
            return False
        return True

    #calcule la position d'atterrissage de la piece
    def obtenir_position_fantome(self):
        ghost_y = self.current_piece.y
        while True:
            can_move = True
            for bx, by in self.current_piece.blocks:
                new_x = self.current_piece.x + bx
                new_y = ghost_y + by + 1
                if new_x < 0 or new_x >= COLL or new_y >= LIGN:
                    can_move = False
                    break
                if new_y >= 0 and self.grille[new_y][new_x] != GRILLE_BG:
                    can_move = False
                    break
            if can_move:
                ghost_y += 1
            else:
                break
        return [(self.current_piece.x + bx, ghost_y + by) for bx, by in self.current_piece.blocks]

    #renvoie la grille resultante d'un placement virtuel sans modifier le vrai jeu
    def simuler_placement(self, grille_base, forme_key, target_x, rotation, start_x):
        piece = Tetromino(forme_key)
        for _ in range(rotation):
            piece.rot()
        piece.x = start_x
        piece.y = 0

        # Fonction interne pour vérifier les collisions pendant la simulation
        def verif_coll_virtuel(px, py):
            for bx, by in piece.blocks:
                nx = px + bx
                ny = py + by
                if nx < 0 or nx >= COLL or ny >= LIGN:
                    return True
                if ny >= 0 and grille_base[ny][nx] != GRILLE_BG:
                    return True
            return False

        #collision immediate
        if verif_coll_virtuel(piece.x, piece.y):
            return None, True, 0

        #deplacement horizontal
        direction = 1 if target_x > piece.x else -1
        while piece.x != target_x:
            if not verif_coll_virtuel(piece.x + direction, piece.y):
                piece.x += direction
            else:
                break

        #descente
        while not verif_coll_virtuel(piece.x, piece.y + 1):
            piece.y += 1

        new_grille = [row[:] for row in grille_base]
        game_over = False

        for bx, by in piece.blocks:
            yy = piece.y + by
            xx = piece.x + bx
            if 0 <= yy < LIGN and 0 <= xx < COLL:
                new_grille[yy][xx] = piece.color
            else:
                if yy < 0:
                    game_over = True

        #nettoyage lignes virtuellement
        new_grille_clean = [row for row in new_grille if GRILLE_BG in row]
        lignes_completees = LIGN - len(new_grille_clean)
        for _ in range(lignes_completees):
            new_grille_clean.insert(0, [GRILLE_BG] * COLL)

        return new_grille_clean, game_over, lignes_completees

    #calcule les heuristiques sur une grille donnee
    def evaluer_grille(self, temp_grille, lignes_completees):
        hauteurs = [0] * COLL
        trous = 0
        hauteur_agregee = 0

        for c in range(COLL):
            trouve_haut = False
            for r in range(LIGN):
                if temp_grille[r][c] != GRILLE_BG:
                    if not trouve_haut:
                        hauteurs[c] = LIGN - r
                        trouve_haut = True
                elif trouve_haut:
                    trous += 1

        hauteur_agregee = sum(hauteurs)
        rugosite = sum(abs(hauteurs[i] - hauteurs[i+1]) for i in range(COLL-1))

        transitions_lignes = 0
        for r in range(LIGN):
            last_cell = True 
            for c in range(COLL):
                current_cell = temp_grille[r][c] != GRILLE_BG
                if current_cell != last_cell:
                    transitions_lignes += 1
                last_cell = current_cell
            if not last_cell: 
                transitions_lignes += 1

        transitions_colonnes = 0
        for c in range(COLL):
            last_cell = False 
            for r in range(LIGN):
                current_cell = temp_grille[r][c] != GRILLE_BG
                if current_cell != last_cell:
                    transitions_colonnes += 1
                last_cell = current_cell
            if not last_cell: 
                transitions_colonnes += 1

        puits = 0
        for c in range(COLL):
            well_depth = 0
            for r in range(LIGN):
                left_filled = (c == 0) or (temp_grille[r][c-1] != GRILLE_BG)
                right_filled = (c == COLL - 1) or (temp_grille[r][c+1] != GRILLE_BG)
                if temp_grille[r][c] == GRILLE_BG and left_filled and right_filled:
                    well_depth += 1
                    puits += well_depth
                else:
                    well_depth = 0

        return lignes_completees, hauteur_agregee, trous, rugosite, transitions_lignes, transitions_colonnes, puits

    #simule un coup pour l'ia
    def simuler_coup(self, x, rotation):
        grille_resultante, game_over, lignes_completees = self.simuler_placement(
            self.grille, self.current_piece.forme_key, x, rotation, self.current_piece.x
        )
        if game_over or grille_resultante is None:
            #donne des valeurs extremement mauvaises si le coup mene au game over
            return 0, 1000, 1000, 1000, 1000, 1000, 1000, True
            
        res = self.evaluer_grille(grille_resultante, lignes_completees)
        return res + (False,)

    #sauvegarde le coup actuel pour l'analyse
    def enregistrer_coup_humain(self):
        etat = {
            "num_coup": self.compteur_coup,
            "grille": [row[:] for row in self.grille],
            "forme": self.current_piece.forme_key,
            "rotation": self.current_piece.rotation_index,
            "x": self.current_piece.x,
            "y": self.current_piece.y,
            "forme_suivante": self.next_piece.forme_key
        }
        self.his.append(etat)
        self.compteur_coup += 1