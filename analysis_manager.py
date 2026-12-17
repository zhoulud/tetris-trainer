# analysis_manager.py
from analyser import TetrisAnalyser
from analysis_renderer import AnalysisRenderer

class AnalysisManager:
    def __init__(self, ai, screen, font, title_font):
        self.analyser = TetrisAnalyser(ai)
        self.renderer = AnalysisRenderer(screen, font, title_font)
        
        self.resultats_analyse = []
        self.analyse_index = 0
        self.profondeur_actuelle = 2

    def analyser_partie(self, jeu, profondeur=2):
        self.profondeur_actuelle = profondeur
        self.resultats_analyse = self.analyser.analyser_partie(jeu, profondeur)
        self.analyse_index = 0

    def afficher(self):
        res = self.resultats_analyse[self.analyse_index] if self.resultats_analyse else None
        self.renderer.afficher(
            res=res,
            index_actuel=self.analyse_index,
            total=len(self.resultats_analyse),
            profondeur=self.profondeur_actuelle
        )

    def naviguer(self, direction):
        if not self.resultats_analyse:
            return
        self.analyse_index = max(0, min(len(self.resultats_analyse) - 1, self.analyse_index + direction))