import random
from itertools import combinations
import copy
import time

def is_header_line(line):
    return "Grid" in line

def parse_line(line, line_number):
    characters = line.replace(" ", "")
    numbers = []
    for character in characters:
        if character.isdigit():
            numbers.append(int(character))
        else:
            raise ValueError(f"Line {line_number}: invalid character: {character}, only integers are allowed")
    if len(numbers) != 81:
        raise ValueError(f"Line {line_number}: {len(numbers)} characters found, 81 expected")
    return numbers

def check_blocks(matrix, line_number):
    for block_row in range(0, 9, 3):
        for block_column in range(0, 9, 3):
            non_zero_numbers = []
            for i in range(block_row, block_row + 3, 1):
                for j in range(block_column, block_column + 3, 1):
                    if matrix[i][j] != 0:
                        non_zero_numbers.append(matrix[i][j])
            if len(set(non_zero_numbers)) != len(non_zero_numbers):
                raise ValueError(f"Line number {line_number}: block: {block_row}, {block_column} contains a double digit")

def make_9x9_matrix(numbers):
    matrix = []
    for i in range(0, 81, 9):
        matrix.append(numbers[i:i+9])
    return matrix

def read_puzzles(file_name):
    puzzles = []
    name = None
    with open(file_name, "r") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if line == "":
                continue
            if is_header_line(line):
                name = line
            else:
                numbers = parse_line(line, line_number)
                matrix = make_9x9_matrix(numbers)
                check_blocks(matrix, line_number)
                if name is None:
                    name = f"Puzzel: {len(puzzles) + 1}"
                puzzles.append((name, matrix))
                name = None
    if not puzzles:
        raise ValueError("No puzzles found in the file")
    return puzzles

def solve_puzzle(matrix, S, max_iter, patience):
    matrix = copy.deepcopy(matrix)
    start = time.perf_counter()
    fixed_numbers = finding_fixed_numbers(matrix)
    possible_blocks = finding_possible_blocks(fixed_numbers)
    initialize_start_state(matrix, fixed_numbers)
    best_matrix, best_score = iterated_local_search(matrix, fixed_numbers, possible_blocks, S, max_iter, patience)
    end = time.perf_counter()
    return best_matrix, best_score, end - start

def show_result(name, solution, score, elapsed_time):
    print(f"Name: {name}")
    print(f"Solved: {'yes' if score == 0 else 'no'}")
    print(f"Score: {score}")
    print(f"Time: {elapsed_time}")
    print("Solution:")
    for row in solution:
        print(" ".join(str(number) for number in row))
    print()

def main():
    S = 3
    max_iter = 2000
    patience = 30
    while True:
        file_name = input("File name: ").strip()
        if file_name == "":
            return
        try:
            puzzles = read_puzzles(file_name)
            break
        except FileNotFoundError:
            print(f"File '{file_name}' not found")
        except ValueError as error:
            print(f"Fout in bestand: {error}")
    for name, matrix in puzzles:
        solution, score, elapsed_time = solve_puzzle(matrix, S, max_iter, patience)
        show_result(name, solution, score, elapsed_time)

def finding_fixed_numbers(matrix):
    fixed_numbers = []
    for i in range(0, 9, 1):
        for j in range(0, 9, 1):
            if matrix[i][j] != 0:
                fixed_numbers.append((i,j))
    return fixed_numbers

def initialize_start_state(matrix, fixed_numbers):
    for block_row in range(0, 9, 3):
        for block_column in range(0, 9, 3):
            missing_numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9]
            for i in range(block_row, block_row + 3):
                for j in range(block_column, block_column + 3):
                    if (i,j) in fixed_numbers:
                        missing_numbers.remove(matrix[i][j])
            random.shuffle(missing_numbers)
            for i in range(block_row, block_row + 3):
                for j in range(block_column, block_column + 3):
                    if (i,j) not in fixed_numbers:
                        random_index = random.randrange(0, len(missing_numbers), 1)
                        matrix[i][j] = missing_numbers[random_index]
                        missing_numbers.remove(missing_numbers[random_index])
    return matrix

def search_operator(matrix, index_1, index_2):
    number_1 = matrix[index_1[0]][index_1[1]]
    number_2 = matrix[index_2[0]][index_2[1]]
    matrix[index_1[0]][index_1[1]] = number_2
    matrix[index_2[0]][index_2[1]] = number_1

def score_of_line(line):
    return 9 - len(set(line))

def score_of_lines(matrix, rows, columns):
    total = 0
    for i in rows:
        total += score_of_line(matrix[i])
    for j in columns:
        column = [row[j] for row in matrix]
        total += score_of_line(column)
    return total

def evaluate(matrix):
    total_score = 0
    for i in range(9):
        total_score += score_of_line(matrix[i])
    for j in range(9):
        column = [row[j] for row in matrix]
        total_score += score_of_line(column)
    return total_score

def non_fixed_cells(block_row, block_column, fixed_numbers):
    cells = []
    for i in range(block_row, block_row + 3, 1):
        for j in range(block_column, block_column + 3, 1):
            if (i,j) not in fixed_numbers:
                cells.append((i,j))
    return cells

def finding_best_swap_in_block(matrix, block_row, block_column, fixed_numbers, current_score):
    non_fixed_cells_list = non_fixed_cells(block_row, block_column, fixed_numbers)
    best_swap = None
    best_score = 10000
    possible_combinations = list(combinations(non_fixed_cells_list,2))
    for cell_1, cell_2 in possible_combinations:
        rows = {cell_1[0], cell_2[0]}
        columns = {cell_1[1], cell_2[1]}
        before = score_of_lines(matrix, rows, columns)
        search_operator(matrix, cell_1, cell_2)
        after = score_of_lines(matrix, rows, columns)
        search_operator(matrix, cell_1, cell_2)
        score = current_score - before + after
        if score <= best_score:
            best_swap = (cell_1, cell_2)
            best_score = score
    return best_swap, best_score

def finding_possible_blocks(fixed_numbers):
    possible_blocks = []
    for i in [0, 3, 6]:
        for j in [0, 3, 6]:
            if len(non_fixed_cells(i, j, fixed_numbers)) >= 2:
                possible_blocks.append((i,j))
    return possible_blocks

def hill_climbing_step(matrix, fixed_numbers, possible_blocks, current_score):
    block_row, block_column = random.choice(possible_blocks)
    best_swap, best_score = finding_best_swap_in_block(matrix, block_row, block_column, fixed_numbers, current_score)
    if best_score <= current_score:
        search_operator(matrix, best_swap[0], best_swap[1])
        return best_score
    return current_score

def random_swap(matrix, fixed_numbers, possible_blocks):
    block_row, block_column = random.choice(possible_blocks)
    cells = non_fixed_cells(block_row, block_column, fixed_numbers)
    possible_combinations = list(combinations(cells,2))
    cell_1, cell_2 = random.choice(possible_combinations)
    search_operator(matrix, cell_1, cell_2)

def iterated_local_search(matrix, fixed_numbers, possible_blocks, S, max_iter, patience = 20):
    current_score = evaluate(matrix)
    best_score = current_score
    best_matrix = copy.deepcopy(matrix)
    for iteration in range(max_iter):
        steps_without_improvement = 0
        while steps_without_improvement < patience and current_score > 0:
            new_score = hill_climbing_step(matrix, fixed_numbers, possible_blocks, current_score)
            if new_score < current_score:
                steps_without_improvement = 0
            else:
                steps_without_improvement += 1
            current_score = new_score
        if current_score < best_score:
            best_score = current_score
            best_matrix = copy.deepcopy(matrix)
        if current_score == 0:
            break
        for n in range(S):
            random_swap(matrix, fixed_numbers, possible_blocks)
        current_score = evaluate(matrix)
    return best_matrix, best_score

if __name__ == "__main__":
    main()
