from settings import *

#classe representant une piece de tetris
class Tetromino:
    #initialise une nouvelle piece
    def __init__(self, forme_key):
        self.forme_key = forme_key
        self.rotations = FORMES[forme_key]
        self.color = FORME_COULEURS[forme_key]
        self.rotation_index = 0
        self.blocks = self.rotations[self.rotation_index]
        self.x = COLL // 2 - 1
        self.y = 0

    #tourne la piece de n crans
    def rot(self, n=1):
        self.rotation_index = (self.rotation_index + n) % len(self.rotations)
        self.blocks = self.rotations[self.rotation_index]

    #annule la derniere rotation
    def undo_rot(self):
        self.rotation_index = (self.rotation_index - 1) % len(self.rotations)
        self.blocks = self.rotations[self.rotation_index]

    #recupere les coordonnees absolues des blocs de la piece
    def get_blocks_absolute_positions(self):
        return [(self.x + bx, self.y + by) for bx, by in self.blocks]

