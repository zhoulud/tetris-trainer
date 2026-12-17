from settings import COLL

class TetrisBrain:
    @staticmethod
    def get_score(heuristiques, weights):
        """Calcule la note d'une configuration à partir des poids de l'IA."""
        lignes_completees, hauteur_agregee, trous, rugosite, trans_l, trans_c, puits = heuristiques
        return (
            weights.get('lignes_completes', 0) * lignes_completees +
            weights.get('hauteur_agregee', 0) * hauteur_agregee +
            weights.get('trous', 0) * trous +
            weights.get('rugosite', 0) * rugosite +
            weights.get('transitions_lignes', 0) * trans_l +
            weights.get('transitions_colonnes', 0) * trans_c +
            weights.get('puits', 0) * puits
        )
    
    def trouver_meilleur_coup(self, game, weights, profondeur=2):
        best_score = -float('inf')
        best_move = None
        
        #liste pour stocker les meilleurs coups de l'etape 1 si on est en P2
        candidats_p1 = []
        
        # 1. Simuler tous les placements de la piece courante
        for rot in range(4):
            for x in range(COLL):
                grille_1, game_over_1, lignes_1 = game.simuler_placement(
                    game.grille, game.current_piece.forme_key, x, rot, game.current_piece.x
                )
                
                if game_over_1 or grille_1 is None:
                    continue 
                
                score_1 = self.get_score(game.evaluer_grille(grille_1, lignes_1), weights)
                
                if profondeur == 1:
                    if score_1 > best_score:
                        best_score = score_1
                        best_move = (x, rot)
                else:
                    candidats_p1.append({
                        'move': (x, rot),
                        'score': score_1,
                        'grille': grille_1,
                        'lignes': lignes_1
                    })

        # IA Gloutonne (retourne immediatement)
        if profondeur == 1:
            if best_move is None:
                return (COLL // 2 - 1, 0), -100000
            return best_move, best_score

        # 2. IA Look-ahead (Profondeur 2) avec optimisation
        if not candidats_p1:
            return (COLL // 2 - 1, 0), -100000
            
        # On ne garde que les 3 meilleurs placements de la piece actuelle pour eviter les freezes
        candidats_p1.sort(key=lambda c: c['score'], reverse=True)
        top_candidats = candidats_p1[:3]
        
        best_score_global = -float('inf')
        best_move_global = None
        
        for candidat in top_candidats:
            best_score_next = -float('inf')
            
            #on teste la next_piece sur cette grille precise
            for rot2 in range(4):
                for x2 in range(COLL):
                    grille_2, game_over_2, lignes_2 = game.simuler_placement(
                        candidat['grille'], game.next_piece.forme_key, x2, rot2, COLL // 2 - 1
                    )
                    
                    if game_over_2 or grille_2 is None:
                        score_2 = -100000
                    else:
                        score_2 = self.get_score(game.evaluer_grille(grille_2, candidat['lignes'] + lignes_2), weights)
                    
                    if score_2 > best_score_next:
                        best_score_next = score_2
                        
            #le score final du coup n°1 est le meilleur etat futur possible
            if best_score_next > best_score_global:
                best_score_global = best_score_next
                best_move_global = candidat['move']

        #securite finale
        if best_move_global is None:
            #si tout mene a la defaite on prend le meilleur de P1
            return top_candidats[0]['move'], top_candidats[0]['score']

        return best_move_global, best_score_global
    
    def evaluer_coup_precis(self, game, weights, x, rot, profondeur=2):
        grille_1, game_over_1, lignes_1 = game.simuler_placement(game.grille, game.current_piece.forme_key, x, rot, game.current_piece.x)
        if game_over_1 or grille_1 is None:
            return -100000
            
        if profondeur == 1:
            return self.get_score(game.evaluer_grille(grille_1, lignes_1), weights)
        else:
            best_score_next = -float('inf')
            for rot2 in range(4):
                for x2 in range(COLL):
                    grille_2, game_over_2, lignes_2 = game.simuler_placement(
                        grille_1, game.next_piece.forme_key, x2, rot2, COLL // 2 - 1
                    )
                    if game_over_2 or grille_2 is None:
                        score_2 = -100000
                    else:
                        score_2 = self.get_score(game.evaluer_grille(grille_2, lignes_1 + lignes_2), weights)
                    if score_2 > best_score_next:
                        best_score_next = score_2
            return best_score_next