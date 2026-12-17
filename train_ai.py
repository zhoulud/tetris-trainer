from ai_genetic import GeneticAlgorithm
import sys

def main():
    ga = GeneticAlgorithm(
        population_taille=20, 
        mutation_taux=0.15, 
        reproduction_taux=0.5
    )

    if ga.charger():
        print("Reprise de l'entraînement à partir de la sauvegarde")
    else:
        print("Nouvel entraînement lancé")

    try:
        def log_progress(gen, ind, perf):
            if ind % 5 == 0:
                print(f" Génération {gen} | Individu {ind}/{ga.population_taille} testé")

        best_weights = ga.entrainer(
            nb_generations=10, 
            callback=log_progress,
            auto_save=True
        )

    except KeyboardInterrupt:
        print("\nEntraînement interrompu par l'utilisateur. Sauvegarde en cours")
        ga.sauvegarder()
        ga.afficher_graphique()
        sys.exit(0)
    
    print("\n Entraînement terminé ! ")
    print(f"Meilleure performance atteinte : {ga.best_performance}")
    print(f"Meilleurs poids trouvés : {ga.best_weights}")

    ga.afficher_graphique()

if __name__ == "__main__":
    main()