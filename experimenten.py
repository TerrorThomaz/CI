#Door dit bestand te runnen, run je het experiment dat is gebruikt voor het verslag. 
#Dit bestand maakt gebruiken van meerdere cpu kernen om het experiment sneller te maken en een meer extensief experiment mogelijk te maken
import random
import time
import csv
from statistics import mean, median
from multiprocessing import Pool
import matplotlib.pyplot as plt
import conceptversie as ils #dit is ons eigen programma

#de S waardes waarnaar we willen kijken
S_waardes = [0,2,4,6,8,10,12,14,16,18,20]
#de patience waardes waaarnaar we willen kijken
Patience_waardes = [5,10,25,50]
#hoeveel iteraties tot we stoppen
max_iter = 2000
#hoeveel runs om een gemiddelde uit te halen
runs = 10

#Dit is de functie waarmee we 1 sudoku laten oplossen op basis van het andere bestand
def een_run (naam, matrix, S, patience, seed):
    #wel zorgen dat elke run een traceerbare seed heeft
    random.seed(seed)

    #haal alle methoden aan die zijn aangemaakt
    ils.evaluated_swaps = 0
    ils.hill_climbing_steps = 0
    ils.random_walks = 0

    #los de sudoku op
    beste_matrix, beste_score, tijd = ils.solve_puzzle(matrix, S, max_iter, patience)

    #sla alles op in een dictionary om het later te kunnen writen naar een csv
    return {"puzzel": naam, "S": S, "patience": patience, "seed": seed, "opgelost": beste_score == 0, "beste_score": beste_score, "tijd_ms": tijd*1000, 
            "evaluaties": ils.evaluated_swaps, "hc_stappen": ils.hill_climbing_steps, "random_walks": ils.random_walks}

#simpele functie om even een percentage te kunnen krijgen, handig voor gemiddelde van booleans
def percentage(waardes):
    return mean(waardes) * 100 

#de functie die wordt gebruikt om een plot te maken van de data, geeft een png terug om vervolgens te gebruiken in het verslag
def plot(rijen, x_as, lijn, y_as, statistiek, y_tekst, png_naam):
    plt.figure(figsize=(8,5))

    #zorgt dat alle dubbele dingen worden verwijderd en alles op volgorde komt
    x_waardes = sorted(set(rij[x_as] for rij in rijen))

    #deze loop tekent voor elke puzzel een aparte lijn
    for lijn_waarde in sorted(set(rij[lijn] for rij in rijen)):
        y_waardes = []
        
        #deze loop gaat door alle verschillende x waardes
        for x_waarde in x_waardes:
            metingen = []
            
            #deze loop kijkt naar elke combinatie van de x waarde en een puzzel (alle runs)
            for rij in rijen:
                
                #als je klaar bent met een puzzel en je alle runs doorlopen hebt
                if rij[x_as] == x_waarde and rij[lijn] == lijn_waarde:
                    metingen.append(rij[y_as])

            #hiervoor bijvoorbeeld statistiek=median of percentage en dan krijg je dat voor alle 10 runs, uiteindelijk bevat dit dus die statistiek van y waardes voor elke x waarde
            y_waardes.append(statistiek(metingen))

        #plot alles
        plt.plot(x_waardes, y_waardes, marker = "o", label = lijn_waarde)

    #zorg dat de streepjes staan bij de juist waardes
    plt.xticks(x_waardes)
    #de namen van de assen
    plt.xlabel(x_as)
    plt.ylabel(y_tekst)
    #legenda
    plt.legend(title = lijn)
    #hulplijn
    plt.grid(alpha=0.3)
    #zorgen dat alles mooi binnen de randen blijft
    plt.tight_layout()
    #opslaan
    plt.savefig(png_naam, dpi=200)
    plt.close()

    #checken of dit bestand wordt uigevoerd als main bestand
if __name__ == "__main__":
    #alles inlezen
    puzzels = ils.read_puzzles("Sudoku-puzzels.txt")

    #settings instellen (de tuple die we mee gaan geven aan een_run)
    settings = [(naam, matrix, S, patience, seed)
                #pak alle namen en de matrixen
                for naam, matrix in puzzels
                #pak alle S en patience waardes, en zet de seed per run gelijk aan de hoeveelste run
                for S in S_waardes 
                for patience in Patience_waardes
                for seed in range(runs)
                ]

    #zorgen dat alles parallel kan runnen op meerdere cpu kernen, want anders was dit veel te traag
    #starmap zorgt ervoor dat elke tuple in instellingen een voor een meegegeven wordt aan een_run
    with Pool() as pool:
        rijen = pool.starmap(een_run, settings)


    #zorg dat alles correct geschreven wordt naar het csv bestand
    with open("resultaten.csv", "w", newline="") as bestand:
        #pak de keys van de dictionary als namen voor de kolommen
        writer = csv.DictWriter(bestand, fieldnames=rijen[0].keys())
        #schrijf de rijen en de kolommen
        writer.writeheader()
        writer.writerows(rijen)
        
    #maak alle png's voor het verslag
    #effect van S per puzzel (patience vast op 25)
    patience_25_rijen = [rij for rij in rijen if rij["patience"] == 25]
    
    plot(patience_25_rijen, "S", "puzzel", "opgelost", percentage, "percentage opgelost", "percentage_opgelost_per_S.png")
    plot(patience_25_rijen, "S", "puzzel", "tijd_ms", median, "mediane tijd tot een uitslag (ms)", "tijd_per_S.png")
    plot(patience_25_rijen, "S", "puzzel", "evaluaties", median, "evaluaties", "evaluaties_per_S.png")
    plot(patience_25_rijen, "S", "puzzel", "random_walks", median, "mediaan aantal random walks", "random_walks_per_S.png")

    #effect van patience (alle runs)
    
    plot(rijen, "S", "patience", "opgelost", percentage, "percentage opgelost", "percentage_opgelost_per_S_en_patience.png")
    plot(rijen, "S", "patience", "tijd_ms", median, "mediane tijd tot een uitslag (ms)", "tijd_per_S_en_patience.png")
    plot(rijen, "S", "patience", "evaluaties", median, "evaluaties", "evaluaties_per_S_en_patience.png")
    plot(rijen, "S", "patience", "random_walks", median, "mediaan aantal random walks", "random_walks_per_S_en_patience.png")