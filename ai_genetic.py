import random
import json
import os
from game_logic import TetrisGame
from ai_brain import TetrisBrain
from multiprocessing import Pool, cpu_count
import signal

def ignorer_signal():
    signal.signal(signal.SIGINT, signal.SIG_IGN)

# isole et simule les parties d'une ia pour le multiprocessing
def evaluer_un_individu(args):
    weights, nb_parties, max_pieces = args
    brain = TetrisBrain()
    total_score = 0
    
    for _ in range(nb_parties):
        game = TetrisGame()
        pieces_played = 0
        while not game.game_over and pieces_played < max_pieces:
            move, _ = brain.trouver_meilleur_coup(game, weights, profondeur=1)
            if move:
                target_x, target_rot = move
                game.current_piece.rot(target_rot)
                direction = 1 if target_x > game.current_piece.x else -1
                while game.current_piece.x != target_x:
                    if not game.move(direction, 0):
                        break
                while game.move(0, 1):
                    pass
                game.lock_piece()
                pieces_played += 1
            else:
                game.game_over = True
        total_score += game.score
        
    return total_score / nb_parties

# classe implementant l'algorithme genetique
class GeneticAlgorithm:
    # initialise l'algorithme avec ses parametres
    def __init__(self, population_taille=50, mutation_taux=0.15, crossover_taux=0.7, reproduction_taux=0.5):
        self.population_taille = population_taille
        self.mutation_taux = mutation_taux
        self.crossover_taux = crossover_taux
        self.reproduction_taux = reproduction_taux
        self.population = []
        self.performances = []
        self.generation = 0
        self.best_performance = 0
        self.best_weights = None
        self.history = []

        self.brain = TetrisBrain()

    # cree un set de poids aleatoires
    def creer_individu_aleatoire(self):
        return {
            'hauteur_agregee': random.uniform(-1, 0),
            'lignes_completes': random.uniform(0, 1),
            'trous': random.uniform(-1, 0),
            'rugosite': random.uniform(-1, 0),
            'transitions_lignes': random.uniform(-1, 0),
            'transitions_colonnes': random.uniform(-1, 0),
            'puits': random.uniform(-1, 0),
            'performance': 0
        }
    
    # normalise les poids entre -1 et 1
    def normaliser(self, individu):
        keys = ['hauteur_agregee', 'lignes_completes', 'trous', 'rugosite', 'transitions_lignes', 'transitions_colonnes', 'puits']
        total = sum(abs(individu.get(k, 0)) for k in keys)
        if total > 0:
            individu.update({k: individu.get(k, 0) / total for k in keys})
        
        individu['hauteur_agregee'] = max(-1, min(0, individu.get('hauteur_agregee', 0)))
        individu['lignes_completes'] = max(0, min(1, individu.get('lignes_completes', 0)))
        individu['trous'] = max(-1, min(0, individu.get('trous', 0)))
        individu['rugosite'] = max(-1, min(0, individu.get('rugosite', 0)))
        individu['transitions_lignes'] = max(-1, min(0, individu.get('transitions_lignes', 0)))
        individu['transitions_colonnes'] = max(-1, min(0, individu.get('transitions_colonnes', 0)))
        individu['puits'] = max(-1, min(0, individu.get('puits', 0)))
        return individu
    
    # cree la population de depart
    def initialiser_population(self):
        self.population = [self.creer_individu_aleatoire() for _ in range(self.population_taille)]
        self.generation = 0
        self.history = []


    
    # selectionne les meilleurs individus pour la reproduction
    def selection_tournoi(self, k=None):
        if k is None:
            k = max(2, int(0.1 * self.population_taille))
        candidats = random.sample(self.population, k)
        return max(candidats, key=lambda ind: ind['performance'])

    # melange des parents
    def croisement_pondere(self, parent1, parent2):
        if random.random() > self.crossover_taux:
            enfant = parent1.copy()
            enfant['performance'] = 0  
            return enfant
        
        enfant = {'performance': 0}
        total_performance = parent1['performance'] + parent2['performance']
        keys = ['hauteur_agregee', 'lignes_completes', 'trous', 'rugosite', 'transitions_lignes', 'transitions_colonnes', 'puits']
        
        if total_performance == 0:
            for key in keys:
                enfant[key] = parent1.get(key, 0) if random.random() < 0.5 else parent2.get(key, 0)
        else:
            w1 = parent1['performance'] / total_performance
            w2 = parent2['performance'] / total_performance
            for key in keys:
                enfant[key] = parent1.get(key, 0) * w1 + parent2.get(key, 0) * w2
        return self.normaliser(enfant)

    # applique des variations aleatoires aux poids
    def mutation(self, individu):
        individu_mute = individu.copy()
        keys = ['hauteur_agregee', 'lignes_completes', 'trous', 'rugosite', 'transitions_lignes', 'transitions_colonnes', 'puits']
        for key in keys:
            if random.random() < self.mutation_taux:
                individu_mute[key] = individu_mute.get(key, 0) + random.gauss(0, 0.2)
        return self.normaliser(individu_mute)

    # retire les moins performants de la population
    def eliminer_faibles(self):
        self.population.sort(key=lambda x: x['performance'], reverse=True)
        nb_survivants = int((1 - self.reproduction_taux) * self.population_taille)
        self.population = self.population[:nb_survivants]

    # gere l'evaluation parallele et la reproduction de la generation
    def evoluer(self, callback=None, nb_parties=3, max_pieces=3000):
        indices_a_evaluer = []
        tâches = []
        
        for i, individu in enumerate(self.population):
            if individu['performance'] == 0:
                indices_a_evaluer.append(i)
                tâches.append((individu, nb_parties, max_pieces))

        if tâches:
            coeurs_alloues = max(1, cpu_count() // 2)
            pool = Pool(processes=coeurs_alloues, initializer=ignorer_signal)
            try:
                resultats = pool.map_async(evaluer_un_individu, tâches).get(timeout=86400)
                pool.close()
                pool.join()
                for idx, score in zip(indices_a_evaluer, resultats):
                    self.population[idx]['performance'] = score
                    if callback:
                        callback(self.generation, idx, score)
            except KeyboardInterrupt:
                pool.terminate()
                pool.join()
                raise KeyboardInterrupt
            


        meilleur = max(self.population, key=lambda x: x['performance'])
        if meilleur['performance'] > self.best_performance:
            self.best_performance = meilleur['performance']
            self.best_weights = {k: v for k, v in meilleur.items() if k != 'performance'}

        avg_performance = sum(ind['performance'] for ind in self.population) / len(self.population)
        self.history.append({
            'generation': self.generation,
            'best_performance': self.best_performance,
            'avg_performance': avg_performance
        })

        self.eliminer_faibles()
        next_generation = []

        if len(self.population) >= 2:
            elite = self.croisement_pondere(self.population[0], self.population[1])
            elite = self.mutation(elite)
            next_generation.append(elite)

        while len(next_generation) < int(self.reproduction_taux * self.population_taille):
            parent1 = self.selection_tournoi()
            parent2 = self.selection_tournoi()
            enfant = self.croisement_pondere(parent1, parent2)
            enfant = self.mutation(enfant)
            next_generation.append(enfant)

        self.population.extend(next_generation)
        self.generation += 1
        return self.best_performance, self.best_weights
    
    # sauvegarde l'etat de l'ia dans un fichier
    def sauvegarder(self, filename="ai_save.json"):
        data = {
            'generation': self.generation,
            'best_performance': self.best_performance,
            'best_weights': self.best_weights,
            'population': self.population,
            'history': self.history
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print("Sauvegarde: gen {}, performance {:.0f}".format(self.generation, self.best_performance))
        return filename

    # charge une ia depuis un fichier
    def charger(self, filename="ai_save.json"):
        if not os.path.exists(filename):
            print("Aucune sauvegarde trouvée")
            return None
        with open(filename, 'r') as f:
            data = json.load(f)
            self.generation = data['generation']
            self.best_performance = data['best_performance']
            self.best_weights = data['best_weights']
            self.population = data['population']
            self.history = data.get('history', [])
            self.population_taille = len(self.population)
            print("Chargé: gen {}, performance {:.2f}".format(self.generation, self.best_performance))
            return self.best_weights

    # lance la boucle d'entrainement complete
    def entrainer(self, nb_generations=50, callback=None, auto_save=True):
        if not self.population:
            self.initialiser_population()
        for gen in range(nb_generations):
            performance, weights = self.evoluer(callback)
            print("Génération {}/{} - Meilleur performance: {:.2f}".format(self.generation, nb_generations, performance))
            print(" Poids: {}".format(weights))
            if auto_save and self.generation % 10 == 0:
                self.sauvegarder()
        if auto_save:
            self.sauvegarder()
        return self.best_weights    
    
    def afficher_graphique(self):
        try:
            import matplotlib.pyplot as plt
        except ImportError:
            print("Matplotlib n'est pas installé. Tapez 'pip install matplotlib' dans votre terminal pour voir le graphique.")
            return

        if not self.history:
            print("aucun historique à afficher.")
            return

        generations = [h['generation'] for h in self.history]
        best_scores = [h['best_performance'] for h in self.history]
        avg_scores = [h['avg_performance'] for h in self.history]

        plt.figure(figsize=(10, 6))
        plt.plot(generations, best_scores, label='Meilleur Score', color='blue', linewidth=2, marker='o')
        plt.plot(generations, avg_scores, label='Score Moyen de la population', color='orange', linestyle='--', linewidth=2)
        
        plt.title("Évolution des performances de l'IA (Algorithme Génétique)", fontsize=14)
        plt.xlabel("Générations", fontsize=12)
        plt.ylabel("Score de performance", fontsize=12)
        plt.legend()
        plt.grid(True, linestyle=':', alpha=0.7)
        
        plt.savefig("evolution_ia.png", dpi=300, bbox_inches='tight')
        print("\nGraphique sauvegardé sous 'evolution_ia.png'")
        try:
            plt.show()
        except KeyboardInterrupt:
            pass
        finally:
            plt.close()