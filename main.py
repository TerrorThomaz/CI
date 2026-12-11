#imports
import random
from itertools import combinations

#preprocessing the data in the file

#reading in the file containing a sudoku puzzle of 81 numbers on each line
with open ("Sudoku-puzzels.txt", "r") as file:
    data = file.read()
    sudoku_puzzles = data.splitlines() #produces a list with each element being a sudoku puzzle we want to solve


#function for turning sudoku puzzle into a 9x9 matrix
def make_9x9_matrix(sudoku_puzzle):
    #removing anything other than numbers e.g. spaces
    numbers = [int(x) for x in sudoku_puzzle.split()]
    
    #our 9x9 matrix will be a list of 9 lists who each contain 9 elements
    matrix = [] #initializing list
    
    for i in range(0, 81, 9): #looping over 9 numbers at a time
        matrix.append(numbers[i:i+9]) #adding a slice of 9 elements of the list to the matrix (slice of a list = a list)
    
    return matrix

#we want to keep track of the fixed numbers i.e. the ones that aren't zero in a list
def finding_fixed_numbers(matrix):
    fixed_numbers = []

    #iterate over rows
    for i in range(0, 9, 1):
        #iterate over columns
        for j in range(0, 9, 1):
            if matrix[i][j] != 0:
                fixed_numbers.append((i,j)) #add index as tuple to our list

    return fixed_numbers

#initialising the start state
def initialize_start_state(matrix, fixed_numbers):
    #we want to iterate over the 9x9 matrix in blocks of 3x3
    for block_row in range(0, 9, 3):
        for block_column in range(0, 9, 3):

            missing_numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9] # numbers we have not yet filled in 

            #now we iterate over the 3x3 block
            for i in range(block_row, block_row + 3):
                for j in range(block_column, block_column + 3):
                    if (i,j) in fixed_numbers: #if we are dealing with a fixed number
                        missing_numbers.remove(matrix[i][j]) #remove from numbers we need to fill in in this block
            
            #shuffle all the remaining numbers in missing_numbers
            random.shuffle(missing_numbers)

            #filling in the empty places
            for i in range(block_row, block_row + 3):
                for j in range(block_column, block_column + 3):
                    if (i,j) not in fixed_numbers:
                        random_index = random.randrange(0, len(missing_numbers), 1) #index of number we are choosing from missing numbers

                        matrix[i][j] = missing_numbers[random_index]
                        missing_numbers.remove(missing_numbers[random_index]) 
    
    return matrix

#search operator that swaps two numbers within a 3x3 matrix
#assumption: numbers to be swapped are not fixed
#input = tuple of row and column index
def search_operator(matrix, index_1, index_2):
    #saving which numbers we want to swap
    number_1 = matrix[index_1[0]][index_1[1]]
    number_2 = matrix[index_2[0]][index_2[1]]

    #swapping numbers
    matrix[index_1[0]][index_1[1]] = number_2
    matrix[index_2[0]][index_2[1]] = number_1

#now we want to evaluate the score of a swap
#score = 9 - number of different numbers

#first we look at the cost of an individual row or column
def score_of_line(line):
    different_numbers = len(set(line)) #works because set throws away double numbers
    score = 9 - different_numbers

    return score

#calculate total cost of matrix with the new swap
#nog te doen: herberekenen!
def evaluate(matrix):
    total_score = 0
    
    #all rows
    for i in range(9):
        total_score += score_of_line(matrix[i])

    #all columns
    for j in range(9):
        column = [row[j] for row in matrix]
        total_score += score_of_line(column)

    return total_score

#implementing the algorhitm
#we will start off by creating some helper functions:

#function that returns a list of all the indexes of non-fixated places of this block
def non_fixed_cells(block_row, block_column, fixed_numbers):
    cells = []
    
    for i in range(block_row, block_row + 3, 1):
        for j in range(block_column, block_column + 3, 1):
            if (i,j) not in fixed_numbers:
                cells.append((i,j))

    return cells

#function that iterates through all possible swaps and returns the best one
def finding_best_swap_in_block(matrix, block_row, block_column, fixed_numbers):
    non_fixed_cells_list = non_fixed_cells(block_row, block_column, fixed_numbers)

    #tracking best swap and its score
    best_swap = None
    best_score = 10000 

    possible_combinations = list(combinations(non_fixed_cells_list,2)) #get all combinations from length 2 excluding with itself or double combinations

    for cell_1, cell_2 in possible_combinations:
        search_operator(matrix, cell_1, cell_2) #executing the swap
        score = evaluate(matrix)
        search_operator(matrix, cell_1, cell_2) #swapping back

        if score <= best_score:
            best_swap = (cell_1, cell_2)
            best_score = score

    return best_swap, best_score

#function that keeps track of blocks that contain at least two non-fixed numbers
def finding_possible_blocks(fixed_numbers):
    possible_blocks = [] #list of (block_row, block_column)

    #check whether a pair contains at least two non-fixed numbers
    for i in [0, 3, 6]:
        for j in [0, 3, 6]:
            if len(non_fixed_cells(i, j, fixed_numbers)) >= 2:
                possible_blocks.append((i,j))

    return possible_blocks

#function that executes the hill climbing step
def hill_climbing_step(matrix, fixed_numbers, possible_blocks, current_score):
    #step 1: choose a random block
    block_row, block_column = random.choice(possible_blocks)

    #step 2: finding best swap
    best_swap, best_score = finding_best_swap_in_block(matrix, block_row, block_column, fixed_numbers)

    #step 3: compare best score to current score
    if best_score <= current_score:
        search_operator(matrix, best_swap[0], best_swap[1])
        return best_score
    return current_score


#testing
matrix = make_9x9_matrix(sudoku_puzzles[0])
fixed_numbers = finding_fixed_numbers(matrix)      # vóór het invullen
possible_blocks = finding_possible_blocks(fixed_numbers)

initialize_start_state(matrix, fixed_numbers)
score = evaluate(matrix)
print("startscore:", score)

for step in range(500):
    score = hill_climbing_step(matrix, fixed_numbers, possible_blocks, score)

print("score na 500 stappen:", score)
print("controle:", evaluate(matrix))   # moet gelijk zijn aan score
