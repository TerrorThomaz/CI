#Door dit bestand te runnen, run je het experiment dat is gebruikt voor het verslag. 
#Dit bestand maakt gebruiken van meerdere cpu kernen om het experiment sneller te maken en een meer extensief experiment mogelijk te maken
import random
import time
import csv
from statistics import mean, median
from multiprocessing import Pool
import matplotlib as plt
import sudoku_ils as ils #dit is ons eigen programma

#de S waardes waarnaar we willen kijken
S_waardes = [0,2,4,6,8,10,12,14,16,18,20]
#de patience waardes waaarnaar we willen kijken
Patience_waardes = [5,10,25,50]
#hoeveel iteraties tot we stoppen
max_iter = 2000
#hoeveel runs om een gemiddelde uit te halen
runs = 10

#Dit is de functie waarmee we 1 sudoku laten oplossen op basis van het andere bestand
def een_run (puzzel_id, S, patience, seed):
    #wel zorgen dat elke run een traceerbare seed heeft
    random.seed(seed)

    #haal alle methoden aan die zijn aangemaakt
    matrix = ils.make_9x9_matrix(ils.sudoku_puzzels[puzzel_id - 1])
    fixed_numbers = ils.finding_fixed_numbers(matrix)
    intialize_9x9 = ils.initialize_start_state(matrix, fixed_numbers)
    possible_blocks = ils.finding_possible_blocks(fixed_numbers)

    #start de timer
    start = time.perf_counter()
    beste_matrix, beste_score, hc_stappen, random_walks = ils.iterated_local_search(matrix, fixed_numbers, possible_blocks, S, max_iter, patience)
    eind = time.perf_counter()

    tijd = eind-start 

    return {"puzzel": puzzel_id, "S": S, "patience": patience, "seed": seed, "opgelost": beste_score == 0, "best_score": beste_score, "tijd_ms": tijd, "evaluaties": } 
 