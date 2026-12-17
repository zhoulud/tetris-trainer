from settings import *
from game_logic import TetrisGame
from tetromino import Tetromino

class TetrisAnalyser:
    def __init__(self, ai):
        self.ai = ai
        self.best_weights = self._charger_weights()

    def _charger_weights(self):
        weights = self.ai.charger("ai_save.json")
        if weights:
            return weights
        return {
            'hauteur_agregee': -0.05,
            'lignes_completes': 0.35,
            'trous': -0.35,
            'rugosite': -0.05,
            'transitions_lignes': -0.08,
            'transitions_colonnes': -0.08,
            'puits': -0.04
        }
    
    def analyser_partie(self, jeu, profondeur=2):
        resultats = []
        for etat in jeu.his:
            num = etat["num_coup"]
            grille = etat["grille"]
            forme = etat["forme"]
            rotation_humain = etat["rotation"]
            x_humain = etat["x"]
            y_humain = etat["y"]
            #recupere la forme suivante (fallback sur 'T' si ancienne sauvegarde)
            forme_suivante = etat.get("forme_suivante", "T")

            jeu_tmp = TetrisGame()
            jeu_tmp.grille = [row[:] for row in grille]
            jeu_tmp.current_piece = Tetromino(forme)
            jeu_tmp.next_piece = Tetromino(forme_suivante)
            jeu_tmp.current_piece.rotation_index = 0
            jeu_tmp.current_piece.blocks = FORMES[forme][0]
            
            #calcule les statistiques du coup humain pour l'explication
            stats_humain = jeu_tmp.simuler_coup(x_humain, rotation_humain)
            
            for _ in range(rotation_humain):
                jeu_tmp.current_piece.rot()
            jeu_tmp.current_piece.x = x_humain
            jeu_tmp.current_piece.y = y_humain

            score_humain = self.ai.brain.evaluer_coup_precis(jeu_tmp, self.best_weights, x_humain, rotation_humain, profondeur)

            while not jeu_tmp.verif_coll(0, 1):
                jeu_tmp.current_piece.y += 1

            grille_humain_final = [row[:] for row in jeu_tmp.grille]
            for bx, by in jeu_tmp.current_piece.blocks:
                yy = jeu_tmp.current_piece.y + by
                xx = jeu_tmp.current_piece.x + bx
                if 0 <= yy < LIGN and 0 <= xx < COLL:
                    grille_humain_final[yy][xx] = jeu_tmp.current_piece.color

            jeu_ai = TetrisGame()
            jeu_ai.grille = [row[:] for row in grille]
            jeu_ai.current_piece = Tetromino(forme)
            jeu_ai.next_piece = Tetromino(forme_suivante)
            meilleur_coup, score_ai = self.ai.brain.trouver_meilleur_coup(jeu_ai, self.best_weights, profondeur)

            if meilleur_coup is None:
                x_ai, rot_ai = None, None
                grille_ai_final = [row[:] for row in grille]
                stats_ai = None
            else:
                x_ai, rot_ai = meilleur_coup
                #calcule les statistiques du coup ia pour l'explication
                stats_ai = jeu_ai.simuler_coup(x_ai, rot_ai)
                
                jeu_ai.current_piece.rotation_index = 0
                jeu_ai.current_piece.blocks = FORMES[forme][0]
                for _ in range(rot_ai):
                    jeu_ai.current_piece.rot()

                jeu_ai.current_piece.x = COLL // 2 - 1
                direction = 1 if x_ai > jeu_ai.current_piece.x else -1
                while jeu_ai.current_piece.x != x_ai:
                    if not jeu_ai.move(direction, 0):
                        break
                x_ai = jeu_ai.current_piece.x 
                jeu_ai.current_piece.y = 0

                while not jeu_ai.verif_coll(0, 1):
                    jeu_ai.current_piece.y += 1

                grille_ai_final = [row[:] for row in jeu_ai.grille]
                for bx, by in jeu_ai.current_piece.blocks:
                    yy = jeu_ai.current_piece.y + by
                    xx = jeu_ai.current_piece.x + bx
                    if 0 <= yy < LIGN and 0 <= xx < COLL:
                        grille_ai_final[yy][xx] = jeu_ai.current_piece.color

            # --- Génération de l'explication ---
            explication = self._generer_explication(meilleur_coup, stats_ai, stats_humain, score_ai, score_humain)
            delta = score_ai - score_humain if score_ai is not None else 0

            resultats.append({
                "num": num,
                "forme": forme,
                "x_humain": x_humain,
                "y_humain": y_humain,
                "rot_humain": rotation_humain,
                "score_humain": score_humain,
                "grille_humain": grille_humain_final,
                "positions_humain": jeu_tmp.current_piece.get_blocks_absolute_positions(),
                "piece_color_humain": FORME_COULEURS[forme],
                "x_ai": x_ai,
                "y_ai": jeu_ai.current_piece.y if meilleur_coup else None,
                "rot_ai": rot_ai,
                "score_ai": score_ai,
                "grille_ai": grille_ai_final,
                "positions_ia": jeu_ai.current_piece.get_blocks_absolute_positions() if meilleur_coup else [],
                "piece_color_ai": FORME_COULEURS[forme],
                "delta": delta,
                "explication": explication
            })

        resultats.sort(key=lambda r: r["num"])
        return resultats
    
    def _generer_explication(self, meilleur_coup, stats_ai, stats_humain, score_ai, score_humain):
        #generation de l'explication textuelle en comparant les stats
        raisons = []
        if meilleur_coup and stats_ai and stats_humain:
            l_h, h_h, t_h, r_h, tl_h, tc_h, p_h, go_h = stats_humain
            l_a, h_a, t_a, r_a, tl_a, tc_a, p_a, go_a = stats_ai
            
            if p_a < p_h: raisons.append("Évite la création d'un puits")
            if t_a < t_h: raisons.append("Crée moins de trous")
            if l_a > l_h: raisons.append(f"Complète {l_a} ligne(s)")
            if r_a < r_h: raisons.append("Garde la surface plus plane")
            if h_a < h_h: raisons.append("Maintient la tour plus basse")
            
            if not raisons:
                if score_ai > score_humain + 0.1:
                    raisons.append("Prépare mieux le terrain pour la suite")
                else:
                    raisons.append("Coup de qualité similaire")
        else:
            raisons.append("Game over inévitable")
        #garde au maximum les 2 raisons principales
        return " | ".join(raisons[:2])