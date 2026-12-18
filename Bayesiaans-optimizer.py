import sys
from bayes_opt import BayesianOptimization
from conceptversie import read_puzzles, solve_puzzle


#time based optimiser: searches the S and patience that give the lowest average solving time
#usage: python Bayesiaans-optimizer.py [file_name]
def optimize(file_name, max_iter=2000, repeats=5, seed=42):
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
        random_state=seed,
    )
    optimizer.maximize(init_points=5, n_iter=15)
    best = optimizer.max
    print(f"Best: S={round(best['params']['S'])}, patience={round(best['params']['patience'])}, average time {-best['target']:.3f} s")
    return best['params']

if __name__ == "__main__":
    optimize(sys.argv[1] if len(sys.argv) > 1 else "Sudoku-puzzels.txt")
