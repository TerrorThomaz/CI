import random
from itertools import combinations
import copy
import time
import sys



#a header line (e.g. 'Grid 01') names the puzzle that follows
def is_header_line(line):
    return "Grid" in line

#turns one line of 81 digits (spaces allowed) into a list of numbers, raises ValueError on bad input
def parse_line(line, line_number):
    characters = line.replace(" ", "") #removing spaces
    numbers = []
    for character in characters:
        if character.isdigit(): #only digits are allowed (0 = empty)
            numbers.append(int(character))
        else:
            raise ValueError(f"Line {line_number}: invalid character: {character}, only integers are allowed")
    #a sudoku has exactly 81 cells
    if len(numbers) != 81:
        raise ValueError(f"Line {line_number}: {len(numbers)} characters found, 81 expected")
    return numbers

#a block may not contain the same given number twice
def check_blocks(matrix, line_number):
    #loop over all 3x3 blocks
    for block_row in range(0, 9, 3):
        for block_column in range(0, 9, 3):
            non_zero_numbers = [] #the given numbers of this block
            for i in range(block_row, block_row + 3, 1):
                for j in range(block_column, block_column + 3, 1):
                    if matrix[i][j] != 0:
                        non_zero_numbers.append(matrix[i][j])
            #set throws away doubles, so a different length means a double digit
            if len(set(non_zero_numbers)) != len(non_zero_numbers):
                raise ValueError(f"Line number {line_number}: block: {block_row}, {block_column} contains a double digit")

#function for turning the list of 81 numbers into a 9x9 matrix
def make_9x9_matrix(numbers):
    #our 9x9 matrix will be a list of 9 lists who each contain 9 elements
    matrix = []
    for i in range(0, 81, 9): #looping over 9 numbers at a time
        #adding a slice of 9 elements of the list to the matrix (slice of a list = a list)
        matrix.append(numbers[i:i+9])
    return matrix

#reads all puzzles from the file, returns a list of (name, matrix)
def read_puzzles(file_name):
    puzzles = []
    name = None #name of the puzzle that is currently being read
    with open(file_name, "r") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if line == "": #skip empty lines
                continue
            if is_header_line(line):
                name = line
            else:
                numbers = parse_line(line, line_number)
                matrix = make_9x9_matrix(numbers)
                check_blocks(matrix, line_number)
                if name is None: #no header found, so we give it a number
                    name = f"Puzzel: {len(puzzles) + 1}"
                puzzles.append((name, matrix))
                name = None #header is used up
    if not puzzles:
        raise ValueError("No puzzles found in the file")
    return puzzles

#runs the iterated local search on one puzzle and times it
def solve_puzzle(matrix, S, max_iter, patience):
    matrix = copy.deepcopy(matrix) #so the original puzzle stays untouched
    start = time.perf_counter()
    fixed_numbers = finding_fixed_numbers(matrix)
    possible_blocks = finding_possible_blocks(fixed_numbers)
    initialize_start_state(matrix, fixed_numbers) #fill every block with 1-9
    best_matrix, best_score = iterated_local_search(matrix, fixed_numbers, possible_blocks, S, max_iter, patience)
    end = time.perf_counter()
    return best_matrix, best_score, end - start

#prints the result of one puzzle
def show_result(name, solution, score, elapsed_time):
    print(f"Name: {name}")
    print(f"Solved: {'yes' if score == 0 else 'no'}") #score 0 = no doubles left in any row or column
    print(f"Score: {score}")
    print(f"Time: {elapsed_time}")
    print("Solution:")
    for row in solution:
        print(" ".join(str(number) for number in row))
    print()

#asks for a positive integer, pressing enter gives the default
def ask_int(question, default):
    while True:
        answer = input(f"{question} [{default}]: ").strip()
        if answer == "":
            return default
        if answer.isdigit() and int(answer) > 0:
            return int(answer)
        print("Please enter a positive integer")

#asks for a file and the parameters, then solves and shows every puzzle in the file
def main():
    max_iter = 2000
    #S = number of random swaps in the random walk after a local optimum (small, e.g. 2-5: too big = starting over, too small = stuck)
    S = ask_int("S (random swaps per restart, advised 2-5)", 3)
    #patience = number of hill climbing steps without improvement before we do the random walk (e.g. 20-50)
    patience = ask_int("Patience (steps without improvement, advised 20-50)", 30)
    #keep asking for a file name until a valid file is given (empty = quit)
    while True:
        file_name = input("File name: ").strip()
        if file_name == "":
            return
        try:
            puzzles = read_puzzles(file_name) #checks the file while reading
            break
        except FileNotFoundError:
            print(f"File '{file_name}' not found")
        except ValueError as error:
            print(f"Fout in bestand: {error}")
    #solve and print every puzzle
    for name, matrix in puzzles:
        solution, score, elapsed_time = solve_puzzle(matrix, S, max_iter, patience)
        show_result(name, solution, score, elapsed_time)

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

#score of an individual row or column
#score = 9 - number of different numbers
def score_of_line(line):
    return 9 - len(set(line)) #works because set throws away double numbers

#calculate total cost of the whole matrix (all rows and all columns)
def evaluate(matrix):
    total_score = 0
    for i in range(9):
        total_score += score_of_line(matrix[i]) #row
        total_score += score_of_line([row[i] for row in matrix]) #column
    return total_score

#function that returns a list of all the indexes of non-fixated places of this block
def non_fixed_cells(block_row, block_column, fixed_numbers):
    cells = []
    for i in range(block_row, block_row + 3, 1):
        for j in range(block_column, block_column + 3, 1):
            if (i,j) not in fixed_numbers:
                cells.append((i,j))
    return cells

#counts how often each digit occurs in every row and every column: row_cnt[i][d], col_cnt[j][d]
def build_cnt(matrix):
    #10 slots per line so digit d can be used directly as index (slot 0 is unused)
    row_cnt = [[0] * 10 for _ in range(9)]
    col_cnt = [[0] * 10 for _ in range(9)]
    for i in range(9):
        for j in range(9):
            d = matrix[i][j]
            row_cnt[i][d] += 1
            col_cnt[j][d] += 1
    return row_cnt, col_cnt


#change in score of one row/column if digit 'out' is replaced by digit 'inn'
def line_delta(cnt, out, inn):
    delta = 0
    if cnt[out] >= 2: delta -= 1 #was dubbel -> verbetering
    if cnt[inn] >= 1: delta += 1 #komt erbij op bestaand cijfer -> verslechtering
    return delta


#change in total score if cell_1 and cell_2 are swapped, only looks at the affected rows and columns
def swap_delta(matrix, row_cnt, col_cnt, cell_1, cell_2):
    delta = 0
    i1, j1 = cell_1
    i2, j2 = cell_2
    d1 = matrix[i1][j1] #the two digits that would trade places
    d2 = matrix[i2][j2]
    if d1 == d2: #swapping equal digits changes nothing
        return 0
    if i1 != i2: #zelfde rij -> rij verandert niet
        delta += line_delta(row_cnt[i1], d1, d2)
        delta += line_delta(row_cnt[i2], d2, d1)
    if j1 != j2: #zelfde kolom -> kolom verandert niet
        delta += line_delta(col_cnt[j1], d1, d2)
        delta += line_delta(col_cnt[j2], d2, d1)
    return delta


#executes the swap and keeps the counts up to date
def apply_swap(matrix, row_cnt, col_cnt, cell_1, cell_2):
    i1, j1 = cell_1
    i2, j2 = cell_2
    d1 = matrix[i1][j1]
    d2 = matrix[i2][j2]
    search_operator(matrix, cell_1, cell_2) #the actual swap
    #update the counts: every digit moves from one cell to the other
    row_cnt[i1][d1] -= 1
    row_cnt[i1][d2] += 1
    row_cnt[i2][d2] -= 1
    row_cnt[i2][d1] += 1
    col_cnt[j1][d1] -= 1
    col_cnt[j1][d2] += 1
    col_cnt[j2][d2] -= 1
    col_cnt[j2][d1] += 1


#function that iterates through all possible swaps and returns the best one
def finding_best_swap_in_block(matrix, row_cnt, col_cnt, block_row, block_column, fixed_numbers, current_score):
    non_fixed_cells_list = non_fixed_cells(block_row, block_column, fixed_numbers)
    #tracking best swap and its score
    best_swap = None
    best_score = 10000
    possible_combinations = list(combinations(non_fixed_cells_list,2)) #get all combinations from length 2 excluding with itself or double combinations
    for cell_1, cell_2 in possible_combinations:
        score = current_score + swap_delta(matrix, row_cnt, col_cnt, cell_1, cell_2) #only the change is calculated, not the whole matrix
        if score <= best_score:
            best_swap = (cell_1, cell_2)
            best_score = score
    return best_swap, best_score

#function that keeps track of blocks that contain at least two non-fixed numbers
def finding_possible_blocks(fixed_numbers):
    possible_blocks = [] #list of (block_row, block_column)
    for i in [0, 3, 6]:
        for j in [0, 3, 6]:
            if len(non_fixed_cells(i, j, fixed_numbers)) >= 2:
                possible_blocks.append((i,j))
    return possible_blocks

#function that executes the hill climbing step
def hill_climbing_step(matrix, row_cnt, col_cnt, fixed_numbers, possible_blocks, current_score):
    #step 1: choose a random block
    block_row, block_column = random.choice(possible_blocks)
    #step 2: finding best swap
    best_swap, best_score = finding_best_swap_in_block(matrix, row_cnt, col_cnt, block_row, block_column, fixed_numbers, current_score)
    #step 3: compare best score to current score
    if best_score <= current_score:
        apply_swap(matrix, row_cnt, col_cnt, best_swap[0], best_swap[1])
        return best_score
    return current_score

#function that performs one random swap within a random block without evaluation
def random_swap(matrix, row_cnt, col_cnt, fixed_numbers, possible_blocks):
    block_row, block_column = random.choice(possible_blocks)
    #get non-fixed cells of this block
    cells = non_fixed_cells(block_row, block_column, fixed_numbers)
    #pairs of cells we can choose from
    possible_combinations = list(combinations(cells,2))
    #randomly choose a combination of cells and swap them
    cell_1, cell_2 = random.choice(possible_combinations)
    apply_swap(matrix, row_cnt, col_cnt, cell_1, cell_2)

#function that executes iterated local search algorithm
def iterated_local_search(matrix, fixed_numbers, possible_blocks, S, max_iter, patience):
    row_cnt, col_cnt = build_cnt(matrix) #counts are kept up to date by apply_swap
    current_score = evaluate(matrix)
    best_score = current_score #best solution found over all iterations
    best_matrix = copy.deepcopy(matrix)
    for iteration in range(max_iter):
        #hill climbing until we've reached a plateau or local optimum
        steps_without_improvement = 0
        while steps_without_improvement < patience and current_score > 0:
            new_score = hill_climbing_step(matrix, row_cnt, col_cnt, fixed_numbers, possible_blocks, current_score)
            if new_score < current_score:
                steps_without_improvement = 0 #we want to count how many steps are without improvement in a row, so if we find improvement it resets to 0
            else:
                steps_without_improvement += 1
            current_score = new_score
        #remember the best matrix so far
        if current_score < best_score:
            best_score = current_score
            best_matrix = copy.deepcopy(matrix)
        if current_score == 0: #solved
            break
        #random walk: S swaps without evaluating
        for n in range(S):
            random_swap(matrix, row_cnt, col_cnt, fixed_numbers, possible_blocks)
        current_score = evaluate(matrix) #the random walk changed the score, so calculate it again
    return best_matrix, best_score



#time based optimiser: searches the S and patience that give the lowest average solving time
#usage: python conceptversie.py optimize [file_name]
def optimize(file_name, max_iter=2000, repeats=5):
    from bayes_opt import BayesianOptimization #only needed here, so main() works without it
    puzzles = read_puzzles(file_name)

    #bayesian optimization maximizes, so we return minus the average time
    #an unsolved puzzle runs all max_iter iterations, so it costs a lot of time and is punished automatically
    def objective_function(S, patience):
        times = []
        for repeat in range(repeats): #the solver is random, so we repeat every setting and average
            for name, matrix in puzzles:
                solution, score, elapsed_time = solve_puzzle(matrix, round(S), max_iter, round(patience)) #S and patience must be integers
                times.append(elapsed_time)
        return -sum(times) / len(times)

    optimizer = BayesianOptimization(
        f=objective_function,
        pbounds={'S': (1, 10), 'patience': (1, 100)},
        random_state=42,
    )
    optimizer.maximize(init_points=5, n_iter=15)
    best = optimizer.max
    print(f"Best: S={round(best['params']['S'])}, patience={round(best['params']['patience'])}, average time {-best['target']:.3f} s")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "optimize":
        optimize(sys.argv[2] if len(sys.argv) > 2 else "Sudoku-puzzels.txt")
    else:
        main()
