import pygame
import sys
from settings import *
from states import ETAT_MENU, ETAT_JEU, ETAT_GAME_OVER, ETAT_AI_PLAY, ETAT_ANALYSE
from interface import MainApp

def run(app):
    running = True
    # ecoute les evenements clavier et de temps
    while running:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

            # gestion des touches en partie classique
            if app.etat == ETAT_JEU and app.jeu:
                # fait tomber la piece selon le timer
                if event.type == app.FALL_EVENT:
                    app.jeu.maj()
                    if app.jeu.game_over:
                        app.etat = ETAT_GAME_OVER
                # gestion des inputs manuels
                elif event.type == pygame.KEYDOWN:
                    match event.key:
                        case pygame.K_LEFT:
                            app.jeu.move(-1, 0)
                        case pygame.K_RIGHT:
                            app.jeu.move(1, 0)
                        case pygame.K_DOWN:
                            app.jeu.move(0, 1)
                        case pygame.K_UP:
                            app.jeu.rot()
                        case pygame.K_SPACE:
                            while app.jeu.move(0, 1):
                                pass

            # gestion du mode ia
            elif app.etat == ETAT_AI_PLAY and app.jeu:
                # ia calcule son coup selon le timer et la profondeur choisie
                if event.type == app.AI_EVENT:
                    if not app.jeu.game_over:
                        move, _ = app.ai.brain.trouver_meilleur_coup(app.jeu, app.best_weights, app.ia_profondeur)
                        if move:
                            target_x, target_rot = move
                            app.jeu.current_piece.rot(target_rot)
                            direction = 1 if target_x > app.jeu.current_piece.x else -1
                            while app.jeu.current_piece.x != target_x:
                                if not app.jeu.move(direction, 0):
                                    break
                            while app.jeu.move(0, 1):
                                pass
                            app.jeu.lock_piece()
                        else:
                            app.jeu.game_over = True
                    else:
                        app.etat = ETAT_GAME_OVER

            elif app.etat == ETAT_ANALYSE:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        app.analysis_manager.naviguer(-1)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        app.analysis_manager.naviguer(1)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if app.etat in [ETAT_JEU, ETAT_AI_PLAY, ETAT_GAME_OVER, ETAT_ANALYSE]:
                        app.etat = ETAT_MENU
                        app.jeu = None

        app.screen.fill(NOIR)

        # affichage du menu principal
        if app.etat == ETAT_MENU:
            app.draw_text_centered("Projet tetris", app.title_font, BLANC, -80)
            app.draw_text_centered("M1 Informatique", app.font, GRIS, -40)
            
            if app.draw_button("JOUER", (LARG // 2 - 75, HAUT // 2 + 10, 150, 40)):
                app.start_game()
                pygame.time.wait(200)
            if app.draw_button("IA DEMO", (LARG // 2 - 75, HAUT // 2 + 60, 150, 40)):
                app.lancer_demo_ia()
                pygame.time.wait(200)
                
            # bouton pour basculer entre la strategie gloutonne et experte
            texte_ia = "IA: EXPERTE (P2)" if app.ia_profondeur == 2 else "IA: GLOUTON (P1)"
            if app.draw_button(texte_ia, (LARG // 2 - 100, HAUT // 2 + 110, 200, 40)):
                app.ia_profondeur = 1 if app.ia_profondeur == 2 else 2
                pygame.time.wait(200)

        # affichage de la fenetre de jeu active
        elif app.etat == ETAT_JEU or app.etat == ETAT_AI_PLAY:
            app.draw_game_grid()
            app.draw_sidebar()

        # affichage de l'ecran de fin de partie
        elif app.etat == ETAT_GAME_OVER:
            app.draw_game_grid()
            app.draw_sidebar()
            overlay = pygame.Surface((LARG, HAUT))
            overlay.set_alpha(200)
            overlay.fill(NOIR)
            app.screen.blit(overlay, (0, 0))
            app.draw_text_centered("GAME OVER", app.title_font, ROUGE, -80)
            app.draw_text_centered(f"Score Final: {app.jeu.score}", app.font, BLANC, -30)
            if app.draw_button("ANALYSER", (LARG // 2 - 160, HAUT // 2 + 20, 150, 40)):
                app.analyser_partie()
                pygame.time.wait(200)
            if app.draw_button("MENU", (LARG // 2 + 10, HAUT // 2 + 20, 100, 40)):
                app.etat = ETAT_MENU
                pygame.time.wait(200)

        elif app.etat == ETAT_ANALYSE:
            app.analysis_manager.afficher()

        pygame.display.flip()
        app.clock.tick(FPS)

    pygame.quit()
    sys.exit()