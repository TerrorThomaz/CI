from random import choice 


#Import the puzzels
with open ("Sudoku-puzzels.txt", "r") as file:
    data = file.read()
    data = data.splitlines()

# splice data into strings of numbers
# splice into matrices of 9x9 and seperate 3x3 chunks

# sum column and row and check if they equal 45 - difference is error
# sum 3x3 chunks and check if they equal 45 - difference is error

# keep track of each row/column their errors and their positions

# pick 1 3x3
# keep track of fixed numbers and their positions
#fill in the empty spaces with numbers 1-9
# make swaps 
#move to next 3x3 and repeat until all 3x3 are filled
# if plattau is reached, random walk


def make_matrix(puzzle):
    matrix = [int(value) for value in puzzle.split()]
    if len(matrix) != 81:
        raise ValueError("Puzzle should contain 81 numbers.")
    
    return [matrix[i:i + 9] for i in range(0, 81, 9)]

#iterate through the data and create a list of sudoku matrices
sudokus = []
for puzzles in data:
    sudokus.append(make_matrix(puzzles))

print(sudokus)


# def evaluate()
#if error
#   update()
def evaluate(matrix):
    error =0
    for i in range (9):
        row_sum = sum(matrix[i])
        col_sum = sum(matrix[j][i] for j in range(9))
        if row_sum != 45:
            error += abs(row_sum - 45)
        if col_sum != 45:
            error += abs(col_sum - 45)
    return error
print("Error:", evaluate(sudokus[0]))


# def update()
#  evaluate()

def update(chunk):
    # loop through the chunk and make swaps to reduce error
    # if error is reduced, keep the swap
    # if error is not reduced, revert the swap
    for i in range(len(chunk)):
        for j in range(i + 1, len(chunk)):
            chunk[i], chunk[j] = chunk[j], chunk[i]  
            if evaluate(chunk) < evaluate(chunk):
                continue
            else:
                chunk[i], chunk[j] = chunk[j], chunk[i]  # revert the swap
        if chunk[i].count(0) > 0:  # If there are still empty spaces
            for i in range(len(chunk)):
                if chunk[i] == 0:
                    new_value = choice([num for num in range(1, 10) if num not in chunk])
                    chunk[i] = new_value




def chunking(matrix):
    chunks = []
    for i in range(0, 9, 3):
        for j in range(0, 9, 3):
            chunk = [matrix[x][y] for x in range(i, i + 3) for y in range(j, j + 3)]
            chunks.append(chunk)
    return chunks

# loop here

#def fill
# for i in chunk
# if i == 0 
# random number between 1-9
# if number is in chunk 
# random number


#def simmulated annealing
# while loop

# while True:
# for chunk
# evaluate(chunk)