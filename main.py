
#Import the puzzels
with open ("Sudoku-puzzels.txt", "r") as file:
    data = file.read()
    data = data.splitlines()

print(data)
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


def make_matrix(string):
    matrix = []
    for i in range(9):
        row = []
        for j in range(9):
            row.append(int(string[i*9 + j]))
        matrix.append(row)
    return matrix

print(make_matrix(data[0]))


# def evaluate()
#if error
#   update()


# def update()
#  evaluate()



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