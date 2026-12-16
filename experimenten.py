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

def een_run (puzzel_id, S, patience, seed):
    random.seed(seed)

    matrix = ils.make_9x9_matrix(ils.sudoku_puzzels[puzzel_id - 1])
    fixed_numbers = ils.finding_fixed numbers