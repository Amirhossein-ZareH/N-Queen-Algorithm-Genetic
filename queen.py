import random
import time
from typing import List, Tuple, Dict
from collections import defaultdict

class NQueensSolver:
    def __init__(self, n: int = 8):
        self.n = n
        self.fitness_cache = {}
    
    def fitness(self, chrom: List[int]) -> int:
        key = tuple(chrom)
        if key in self.fitness_cache:
            return self.fitness_cache[key]
        
        conflicts = 0
        for i in range(self.n):
            for j in range(i + 1, self.n):
                if chrom[i] == chrom[j] or abs(chrom[i] - chrom[j]) == abs(i - j):
                    conflicts += 1
        
        self.fitness_cache[key] = conflicts
        return conflicts
    
    def detailed_fitness(self, chrom: List[int]) -> Tuple[int, Dict]:
        conflicts = 0
        details = defaultdict(list)
        
        for i in range(self.n):
            for j in range(i + 1, self.n):
                if chrom[i] == chrom[j]:
                    conflicts += 1
                    details['rows'].append((i, j))
                elif abs(chrom[i] - chrom[j]) == abs(i - j):
                    conflicts += 1
                    details['diagonals'].append((i, j))
        
        return conflicts, dict(details)
    
    def genetic_solve(self, pop_size=100, max_gen=1000) -> List[int]:
        pop = [random.sample(range(self.n), self.n) for _ in range(pop_size)]
        
        for gen in range(max_gen):
            pop.sort(key=self.fitness)
            best = pop[0]
            
            if self.fitness(best) == 0:
                print(f" GA: Solution at gen {gen}")
                return best
            
            new_pop = pop[:10]
            
            while len(new_pop) < pop_size:
                p1 = min(random.sample(pop, 3), key=self.fitness)
                p2 = min(random.sample(pop, 3), key=self.fitness)
                
                pt = random.randint(1, self.n-2)
                child = p1[:pt] + p2[pt:]
                
                if random.random() < 0.1:
                    child[random.randint(0, self.n-1)] = random.randint(0, self.n-1)
                
                new_pop.append(child)
            
            pop = new_pop
        
        return min(pop, key=self.fitness)
    
    def min_conflicts_solve(self, max_steps=1000) -> List[int]:     
        board = list(range(self.n))
        random.shuffle(board)
        
        for step in range(max_steps):
            conflicts = []
            for col in range(self.n):
                for other in range(self.n):
                    if col != other and (board[col] == board[other] or 
                                        abs(board[col] - board[other]) == abs(col - other)):
                        conflicts.append(col)
                        break
            
            if not conflicts:
                print(f" Min-Conflicts: Solution at step {step}")
                return board
            
            col = random.choice(conflicts)
            
            best_row = board[col]
            min_conflicts = float('inf')
            
            for row in range(self.n):
                if row != board[col]:
                    board[col] = row
                    conflicts = self.fitness(board)
                    if conflicts < min_conflicts:
                        min_conflicts = conflicts
                        best_row = row
                    board[col] = best_row
            
            board[col] = best_row
        
        return board
    
    def hybrid_solve(self, pop_size=50, max_gen=500) -> List[int]:
        pop = [random.sample(range(self.n), self.n) for _ in range(pop_size)]
        
        for gen in range(max_gen):
            pop.sort(key=self.fitness)
            best = pop[0]
            
            if self.fitness(best) == 0:
                print(f" Hybrid: Solution at gen {gen}")
                return best
            
            for i in range(min(5, len(pop))):
                pop[i] = self._hill_climb(pop[i])
            
            new_pop = pop[:10]
            
            while len(new_pop) < pop_size:
                parents = [min(random.sample(pop, 3), key=self.fitness) for _ in range(2)]
                
                child = []
                for i in range(self.n):
                    child.append(parents[random.randint(0, 1)][i])
                
                if random.random() < 0.15 * (1 - gen/max_gen):
                    child[random.randint(0, self.n-1)] = random.randint(0, self.n-1)
                
                new_pop.append(child)
            
            pop = new_pop[:pop_size]
        
        return min(pop, key=self.fitness)
    
    def _hill_climb(self, chrom: List[int], steps=100) -> List[int]:
        current = chrom[:]
        current_fit = self.fitness(current)
        
        for _ in range(steps):
            neighbor = current[:]
            col = random.randint(0, self.n-1)
            new_row = random.randint(0, self.n-1)
            
            if new_row != neighbor[col]:
                neighbor[col] = new_row
                neighbor_fit = self.fitness(neighbor)
                
                if neighbor_fit < current_fit:
                    current = neighbor
                    current_fit = neighbor_fit
        
        return current
    
    def backtracking_solve(self) -> List[int]:
        board = [-1] * self.n
        
        def is_safe(row, col):
            for c in range(col):
                if board[c] == row or abs(board[c] - row) == abs(c - col):
                    return False
            return True
        
        def backtrack(col=0):
            if col >= self.n:
                return True
            
            for row in range(self.n):
                if is_safe(row, col):
                    board[col] = row
                    if backtrack(col + 1):
                        return True
                    board[col] = -1
            return False
        
        backtrack()
        return board

def print_board(solution: List[int]):
    n = len(solution)
    
    print("\n" + "=" * (n * 2 + 3))
    print(" " * ((n - 4) // 2) + "CHESS BOARD")
    print("=" * (n * 2 + 3))
    
    for row in range(n):
        line = "| "
        for col in range(n):
            if solution[col] == row:
                line += "♛ "
            else:
                line += "□ " if (row + col) % 2 == 0 else "■ "
        line += "|"
        print(line)
    
    print("=" * (n * 2 + 3))
    print(f"Solution: {solution}\n")

def benchmark_algorithms(n=8):
    solver = NQueensSolver(n)
    
    print("=" * 60)
    print(f"N-QUEENS ALGORITHMS (N={n})")
    print("=" * 60)
    
    algorithms = [
        ("Backtracking", solver.backtracking_solve),
        ("Min-Conflicts", solver.min_conflicts_solve),
        ("Genetic Algorithm", lambda: solver.genetic_solve(100, 500)),
        ("Hybrid GA", lambda: solver.hybrid_solve(50, 300))
    ]
    
    results = []
    
    for name, func in algorithms:
        print(f"\n Running {name}...")
        start = time.time()
        
        try:
            solution = func()
            elapsed = time.time() - start
            fitness = solver.fitness(solution)
            valid = fitness == 0
            
            results.append({
                'name': name,
                'time': elapsed,
                'fitness': fitness,
                'valid': valid,
                'solution': solution
            })
            
            status = " VALID" if valid else f" {fitness} conflicts"
            print(f"   Time: {elapsed:.3f}s | Fitness: {fitness} | {status}")
            
        except Exception as e:
            print(f"    Error: {e}")
            results.append({'name': name, 'error': str(e)})
    
    print("\n" + "=" * 60)
    print(" SUMMARY")
    print("=" * 60)
    
    valid_algorithms = [r for r in results if r.get('valid', False)]
    
    if valid_algorithms:
        fastest = min(valid_algorithms, key=lambda x: x['time'])
        print(f" Fastest: {fastest['name']} ({fastest['time']:.3f}s)")
        
        for r in results:
            if 'time' in r:
                print(f"   {r['name']:15} {r['time']:.3f}s ({r['fitness']} conflicts)")
    else:
        print(" No algorithm found a perfect solution")
        best = min([r for r in results if 'fitness' in r], key=lambda x: x['fitness'])
        print(f"Best attempt: {best['name']} with {best['fitness']} conflicts")
    
    if valid_algorithms:
        best_solution = min(valid_algorithms, key=lambda x: x['time'])['solution']
        print_board(best_solution)
    elif results[0].get('solution'):
        print_board(results[0]['solution'])

def interactive_solver():
    """Interactive solver with options"""
    print("=" * 60)
    print(" N-QUEENS PROBLEM SOLVER")
    print("=" * 60)
    
    while True:
        try:
            n = int(input("\nEnter board size (4-20, 0 to exit): "))
            if n == 0:
                break
            if n < 4 or n > 20:
                print("Please enter between 4 and 20")
                continue
            
            print("\nSelect algorithm:")
            print("1. Backtracking (Exact, slow for N>12)")
            print("2. Min-Conflicts (Fast heuristic)")
            print("3. Genetic Algorithm (Evolutionary)")
            print("4. Hybrid GA (Combined)")
            print("5. Benchmark all")
            
            choice = input("\nChoice (1-5): ").strip()
            
            solver = NQueensSolver(n)
            
            if choice == '1':
                print("\n Running Backtracking...")
                solution = solver.backtracking_solve()
            elif choice == '2':
                print("\n Running Min-Conflicts...")
                solution = solver.min_conflicts_solve()
            elif choice == '3':
                print("\n Running Genetic Algorithm...")
                solution = solver.genetic_solve()
            elif choice == '4':
                print("\n Running Hybrid GA...")
                solution = solver.hybrid_solve()
            elif choice == '5':
                benchmark_algorithms(n)
                continue
            else:
                print("Invalid choice")
                continue
            
            fitness = solver.fitness(solution)
            print(f"\nSolution fitness: {fitness} conflicts")
            
            if n <= 20:
                print_board(solution)
            
            if fitness == 0:
                print(" PERFECT SOLUTION FOUND!")
            else:
                print(" Solution has conflicts")
            
        except ValueError:
            print("Please enter a valid number")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "benchmark":
            n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
            benchmark_algorithms(n)
        elif sys.argv[1] == "solve":
            n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
            solver = NQueensSolver(n)
            solution = solver.hybrid_solve()
            print(f"Solution for N={n}: {solution}")
            print_board(solution)
    else:
        interactive_solver()