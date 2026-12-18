#imports
import random
from itertools import combinations
import copy
import time

#functions for checking whether input has the right format:
#checks whether a line is a name or a puzzle line
def is_header_line(line):
    if "Grid" in line:
        return True
    else: 
        return False

#turns line of puzzle in list of 81 numbers
def parse_line(line, line_number):
    characters = line.replace(" ", "") #removes spaces
    
    numbers = []

    for character in characters:
        if character.isdigit(): #check if it is a number
            numbers.append(int(character)) #add to list of numbers
        else:
            raise ValueError(f"Line {line_number}: invalid character: {character}, only integers are allowed")
    
    #checks whether there are 81 numbers
    if len(numbers) != 81:
        raise ValueError(f"Line number {line_number}: {len(numbers)} characters found, 81 expected")
    
    return numbers

#checks that given digits do not appear twice in a 3x3 block
def check_blocks(matrix, line_number):
    #iterate over blocks
    for block_row in range(0, 9, 3):
        for block_column in range(0, 9, 3):
            non_zero_numbers = [] 
            
            #iterate over a block
            for i in range(block_row, block_row + 3, 1):
                for j in range(block_column, block_column + 3, 1):
                    if matrix[i][j] != 0:
                        non_zero_numbers.append(matrix[i][j]) #add to list
            
            #check if there are any double digits in a block
            if len(set(non_zero_numbers)) != len(non_zero_numbers): #a set removes any double digits, so if there aren't any, the length should be the same
                raise ValueError(f"Line number {line_number}: block: {block_row}, {block_column} contains a double digit")

#function for turning sudoku puzzle into a 9x9 matrix
def make_9x9_matrix(numbers):
    #our 9x9 matrix will be a list of 9 lists who each contain 9 elements
    matrix = [] #initializing list
    
    for i in range(0, 81, 9): #looping over 9 numbers at a time
        matrix.append(numbers[i:i+9]) #adding a slice of 9 elements of the list to the matrix (slice of a list = a list)
    
    return matrix

#functions for  reading in the puzzles:
#function that reads in all the puzzles from the file and returns a list of (name, matrix)
def read_puzzles(file_name):
    #initializing the list puzzles and the name of the puzzle
    puzzles = []
    name = None

    with open(file_name, "r") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip() 

            if line == "": #skip empty lines
                continue

            if is_header_line(line): #checks if puzzle already has a name
                name = line
            else:
                numbers = parse_line(line, line_number) #turn into list of 81 numbers
                matrix = make_9x9_matrix(numbers)
                check_blocks(matrix, line_number)
                
                if name is None:
                    name = f"Puzzle: {len(puzzles) + 1}" #gives the puzzle a name if it doesn't have one
                puzzles.append((name, matrix)) #add to list
                name = None 
    
    if not puzzles: #checks if list is empty
        raise ValueError("No puzzles found in the file")
    
    return puzzles

#function that solves a puzzle and times how long it takes
def solve_puzzle(matrix, S, max_iter, patience):
    matrix = copy.deepcopy(matrix) #so we don't change original matrix

    start = time.perf_counter() #start time

    #calculating values of parameters necessary for running ILS
    fixed_numbers = finding_fixed_numbers(matrix)
    possible_blocks = finding_possible_blocks(fixed_numbers)
    initialize_start_state(matrix, fixed_numbers)
    
    #running ILS
    best_matrix, best_score = iterated_local_search(matrix, fixed_numbers, possible_blocks, S, max_iter, patience)
    
    end = time.perf_counter() #end time

    return best_matrix, best_score, end - start #end - start = how long it took

#function for showing result
def show_result(name, solution, score, elapsed_time):
    print(f"Name: {name}")
    print(f"Solved: {'yes' if score == 0 else 'no'}")
    print(f"Score: {score}")
    print(f"Time: {elapsed_time}")
    print("Solution:")
    for row in solution:
        print(" ".join(str(number) for number in row)) #so it looks cleaner
    print()

#asks for a positive integer, pressing enter gives the default
def ask_int(question, default):
    while True:
        answer = input(f"{question} [{default}]: ").strip() #getting value from input console
        if answer == "": #no answer -> use default value
            return default
        if answer.isdigit() and int(answer) > 0: #check if it is positive integer
            return int(answer)
        print("Please enter a positive integer")

#asks user for filename and values of S and patience + solves all puzzles and shows results
def main():
    #standard values
    #for both S and patience the "best" standard values were calculated using a Bayesian optimizer
    max_iter = 2000

    #S = number of random swaps in the random walk after a local optimum (small, e.g. 2-5: too big = starting over, too small = stuck)
    S = ask_int("S (random swaps per restart, advised 2-5)", 2)

    #patience = number of hill climbing steps without improvement before we do the random walk (e.g. 20-50)
    patience = ask_int("Patience (steps without improvement, advised 20-50)", 16)
    
    while True:
        file_name = input("File name: ").strip() #getting file name from input console
        if file_name == "":
            return #empty file name means stopping
        try:
            puzzles = read_puzzles(file_name)
            break #reading in done
        except FileNotFoundError:
            print(f"File '{file_name}' not found") #error for if file name isn't found
        except ValueError as error:
            print(f"Error in file: {error}") #error found in file 
    
    #calculate solution and result for each puzzle in the list
    for name, matrix in puzzles:
        solution, score, elapsed_time = solve_puzzle(matrix, S, max_iter, patience)
        show_result(name, solution, score, elapsed_time)

#functions for solving the sudoku:
#we want to keep track of the fixed numbers i.e. the ones that aren't zero in a list
def finding_fixed_numbers(matrix):
    fixed_numbers = []

    #iterate over rows
    for i in range(0, 9, 1):
        #iterate over columns
        for j in range(0, 9, 1):
            if matrix[i][j] != 0: #every number that isn't 0 is fixed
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

#first we look at the score of an individual row or column
def score_of_line(line):
    different_numbers = len(set(line)) #works because set throws away double numbers
    score = 9 - different_numbers
    
    return score

#calculate total cost of matrix with the new swap
def evaluate(matrix):
    total_score = 0

    for i in range(9):
        total_score += score_of_line(matrix[i]) #all rows
        total_score += score_of_line([row[i] for row in matrix]) #all columns

    return total_score

#implementing the algorhitm
#we will start off by creating some helper functions:

#function that returns a list of all the indexes of non-fixed places of this block
def non_fixed_cells(block_row, block_column, fixed_numbers):
    cells = []

    #iterate over the 3x3 block
    for i in range(block_row, block_row + 3, 1):  
        for j in range(block_column, block_column + 3, 1):
            if (i,j) not in fixed_numbers: #we want to add the numbers that are not fixed
                cells.append((i,j))

    return cells

#counts how often each digit occurs in every row and every column: row_cnt[i][d], col_cnt[j][d]
def build_count(matrix):
    #10 slots per line so digit d can be used directly as index (slot 0 is unused)
    row_count = [[0] * 10 for _ in range(9)]
    column_count = [[0] * 10 for _ in range(9)]

    for i in range(9):
        for j in range(9):
            d = matrix[i][j]
            row_count[i][d] += 1
            column_count[j][d] += 1
    return row_count, column_count


#change in score of one row/column if digit 'out' is replaced by digit 'inn'
def line_delta(count, out, inn):
    delta = 0
    if count[out] >= 2: delta -= 1 #was double -> improvement
    if count[inn] >= 1: delta += 1 #added to existing number -> deterioration
    
    return delta

#counters to be used for the experiment
evaluated_swaps = 0
hill_climbing_steps = 0
random_walks = 0

#change in total score if cell_1 and cell_2 are swapped, only looks at the affected rows and columns
def swap_delta(matrix, row_count, column_count, cell_1, cell_2):
    #count how many times this function is called
    global evaluated_swaps 
    evaluated_swaps += 1

    delta = 0
    i1, j1 = cell_1
    i2, j2 = cell_2

    d1 = matrix[i1][j1] #the two digits that would trade places
    d2 = matrix[i2][j2]

    if d1 == d2: #swapping equal digits changes nothing
        return 0
    if i1 != i2: #same row -> row doesn't change
        delta += line_delta(row_count[i1], d1, d2)
        delta += line_delta(row_count[i2], d2, d1)

    if j1 != j2: #same column -> column doesn't change
        delta += line_delta(column_count[j1], d1, d2)
        delta += line_delta(column_count[j2], d2, d1)
    return delta


#executes the swap and keeps the counts up to date
def apply_swap(matrix, row_count, column_count, cell_1, cell_2):
    i1, j1 = cell_1
    i2, j2 = cell_2

    d1 = matrix[i1][j1]
    d2 = matrix[i2][j2]

    search_operator(matrix, cell_1, cell_2) #the actual swap

    #update the counts: every digit moves from one cell to the other
    row_count[i1][d1] -= 1
    row_count[i1][d2] += 1
    row_count[i2][d2] -= 1
    row_count[i2][d1] += 1
    column_count[j1][d1] -= 1
    column_count[j1][d2] += 1
    column_count[j2][d2] -= 1
    column_count[j2][d1] += 1


#function that iterates through all possible swaps and returns the best one
def finding_best_swap_in_block(matrix, row_count, column_count, block_row, block_column, fixed_numbers, current_score):
    non_fixed_cells_list = non_fixed_cells(block_row, block_column, fixed_numbers)
    #tracking best swap and its score
    best_swap = None
    best_score = 10000 #really high number that isn't possible so it gets replaced after the first iteration

    possible_combinations = list(combinations(non_fixed_cells_list,2)) #get all combinations from length 2 excluding with itself or double combinations

    for cell_1, cell_2 in possible_combinations:
        score = current_score + swap_delta(matrix, row_count, column_count, cell_1, cell_2) #only the change is calculated, not the whole matrix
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
def hill_climbing_step(matrix, row_count, column_count, fixed_numbers, possible_blocks, current_score):
    #step 1: choose a random block
    block_row, block_column = random.choice(possible_blocks)

    #step 2: finding best swap
    best_swap, best_score = finding_best_swap_in_block(matrix, row_count, column_count, block_row, block_column, fixed_numbers, current_score)

    #step 3: compare best score to current score
    if best_score <= current_score:
        apply_swap(matrix, row_count, column_count, best_swap[0], best_swap[1])
        return best_score

    return current_score

#function that performs one random swap within a random block without evaluation
def random_swap(matrix, row_count, column_count, fixed_numbers, possible_blocks):
    #choose random block with at least two non-fixed cells
    block_row, block_column = random.choice(possible_blocks)

    #get non-fixed cells of this block
    cells = non_fixed_cells(block_row, block_column, fixed_numbers)

    #pairs of cells we can choose from
    possible_combinations = list(combinations(cells,2)) #get all combinations from length 2 excluding with itself or double combinations

    #randomly choose a combination of cells and swap them
    cell_1, cell_2 = random.choice(possible_combinations)
    apply_swap(matrix, row_count, column_count, cell_1, cell_2)

#function that executes iterated local search algorithm
def iterated_local_search(matrix, fixed_numbers, possible_blocks, S, max_iter, patience):
    global hill_climbing_steps, random_walks

    row_count, column_count = build_count(matrix) #counts are kept up to date by apply_swap
    current_score = evaluate(matrix)
    best_score = current_score
    best_matrix = copy.deepcopy(matrix)

    for iteration in range(max_iter):
        #hill climbing until we've reached a plateau or local optimum
        steps_without_improvement = 0

        while steps_without_improvement < patience and current_score > 0:
            new_score = hill_climbing_step(matrix, row_count, column_count, fixed_numbers, possible_blocks, current_score)

            #count how many times we take
            hill_climbing_steps += 1

            if new_score < current_score:
                steps_without_improvement = 0 #we want to count how many steps are without improvement in a row, so if we find improvement it resets to 0
            else:
                steps_without_improvement += 1 
            current_score = new_score
        
        
        if current_score < best_score: #compare current score to best score and if it is better i.e. lower, it becomes our new best matrix and score
            best_score = current_score
            best_matrix = copy.deepcopy(matrix)

        if current_score == 0: #if our score is 0, we've found our solution
            break

        #random walk: S swaps without evaluating
        for n in range(S):
            random_swap(matrix, row_count, column_count, fixed_numbers, possible_blocks)
        
        #count how many times a random walk is performed
        random_walks += 1
        current_score = evaluate(matrix)

    return best_matrix, best_score

#running main
if __name__ == "__main__":
    main()