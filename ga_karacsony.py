# Karácsonyi ajándékvásárlás 180 000 Ft-ból genetikus algoritmussal
import random

people = ["Réka", "Panna", "Jani", "Ármin", "Kristóf", "Dóri", "Jankó"]
# Réka, Panna, Jani és Ármin gyerekek; Kristóf, Dóri és Jankó felnőttek

# Kromoszóma-reprezentáció: 21 hosszú lista, 1 = megveszem, 0 = nem veszem
items = [
    # ajándék, ár (Ft), pont (mennyire örülne), kinek (index a people listában)
    ["Robot cica", 5000, 10, 0],
    ["LEGO Duplo készlet", 9990, 7, 0],
    ["Társasjáték: Azul Kids", 11990, 4, 0],
    ["Társasjáték: Kódfejtők", 9990, 10, 1],
    ["Baba", 8990, 7, 1],
    ["LEGO Friends készlet", 12990, 4, 1],
    ["Társasjáték: Bombairtók", 13390, 10, 2],
    ["LEGO City készlet", 12990, 7, 2],
    ["Társasjáték: dnup", 4616, 4, 2],
    ["Pulóver", 20000, 7, 3],
    ["GTA 6 (PS5)", 32799, 10, 3],
    ["Téli ruha szett", 11990, 4, 3],
    ["Ergonomikus irodai szék", 100000, 10, 4],
    ["LEGO sakk", 28000, 7, 4],
    ["Társasjáték: Időhurok", 6990, 4, 4],
    ["Masszázs kupon", 15000, 10, 5],
    ["Kozmetikai szett", 7990, 7, 5],
    ["Pulóver", 9990, 4, 5],
    ["Dragon Ball LEGO", 54000, 10, 6],
    ["Pulóver", 9990, 7, 6],
    ["Férfi pipere csomag", 6990, 4, 6],
]

budget = 180000
PENALTY = 20   # pontlevonás, ha valaki nem kap ajándékot, vagy ha többet kap egynél
population_size = 100
chromosome_size = len(items)
generation = 100
mutation_rate = 0.5
crossover_rate = 0.9
elite = 2
allel = [0, 1]


def init_population(population_size, chromosome_size, allel):
    population = []
    for _ in range(population_size):
        candidate = []
        for _ in range(chromosome_size):
            candidate.append(random.choice(allel))
        population.append(candidate)
    return population


def calculate_fitness(candidate):
    total_price = 0
    total_points = 0
    gifts = [0] * len(people)      # ki hány ajándékot kap
    for i in range(len(candidate)):
        if candidate[i] == 1:
            total_price += items[i][1]
            total_points += items[i][2]
            gifts[items[i][3]] += 1
    if total_price > budget:
        return 0          # túlköltöttük a keretet: rossz megoldás
    score = total_points
    for g in gifts:
        if g == 0:
            score -= PENALTY               # valaki nem kapott ajándékot
        if g > 1:
            score -= PENALTY * (g - 1)     # valaki egynél többet kapott
    if score < 0:
        return 0
    return score


def calculate_fitness_population(population):
    fitness_scores = []
    for candidate in population:
        fitness_scores.append(calculate_fitness(candidate))
    return fitness_scores


def tournament(population, scores):
    fighter1 = random.randint(0, len(population) - 1)
    fighter2 = random.randint(0, len(population) - 1)
    if scores[fighter1] >= scores[fighter2]:
        winner = fighter1
    else:
        winner = fighter2
    return population[winner]


def crossover_two_points(parent1, parent2):
    crossover_points = [random.randint(1, len(parent1) - 1), random.randint(1, len(parent1) - 1)]
    crossover_points.sort()
    child1 = parent1[0:crossover_points[0]] + parent2[crossover_points[0]:crossover_points[1]] + parent1[crossover_points[1]:]
    child2 = parent2[0:crossover_points[0]] + parent1[crossover_points[0]:crossover_points[1]] + parent2[crossover_points[1]:]
    return child1, child2


def mutate(candidate, mutation_rate, allel):
    chance = random.random()
    if chance <= mutation_rate:
        mutation_point = random.randint(0, len(candidate) - 1)
        old = candidate[mutation_point]
        success = False
        while not success:
            candidate[mutation_point] = random.choice(allel)
            if old != candidate[mutation_point]:
                success = True
    return candidate


def get_best(population, scores):
    max_value = max(scores)
    max_index = scores.index(max_value)
    return population[max_index], max_value, max_index


def select_k_elite(population, scores, k):
    # a k legjobb egyed (az eredeti listák nem változnak)
    order = sorted(range(len(population)), key=lambda i: scores[i], reverse=True)
    return [population[i][:] for i in order[:k]]


def run_ga(population_size, generation, mutation_rate, crossover_rate, elite, seed=None, verbose=False):
    random.seed(seed)
    population = init_population(population_size, chromosome_size, allel)
    scores = calculate_fitness_population(population)
    history = [max(scores)]           # generációnként a legjobb fitness
    for i in range(generation):
        new_population = select_k_elite(population, scores, elite)   # elitizmus
        while len(new_population) < population_size:
            parent1 = tournament(population, scores)
            parent2 = tournament(population, scores)
            if random.random() <= crossover_rate:
                child1, child2 = crossover_two_points(parent1, parent2)
            else:
                child1, child2 = parent1[:], parent2[:]
            child1 = mutate(child1, mutation_rate, allel)
            child2 = mutate(child2, mutation_rate, allel)
            new_population.append(child1)
            new_population.append(child2)
        population = new_population[:population_size]
        scores = calculate_fitness_population(population)
        best, best_score, _ = get_best(population, scores)
        history.append(best_score)
        if verbose and i % 10 == 0:
            print("Az", i, ". generációban a legjobb megoldás:", best_score, "pont")
    best, best_score, _ = get_best(population, scores)
    return best, best_score, history


def print_basket(candidate):
    total_price = 0
    for i in range(len(candidate)):
        if candidate[i] == 1:
            print(f"  {people[items[i][3]]:8s} {items[i][0]:32s} {items[i][1]:6d} Ft  {items[i][2]:3d} pont")
            total_price += items[i][1]
    print("Összesen:", total_price, "Ft,", calculate_fitness(candidate), "pont")


if __name__ == "__main__":
    print("Kívánságlisták:")
    [print("  ", index, people[item[3]], "-", item[0], "ára:", item[1], "Ft, pont:", item[2]) for index, item in enumerate(items)]
    best, best_score, history = run_ga(population_size, generation, mutation_rate,
                                       crossover_rate, elite, seed=1, verbose=True)
    print("A legjobb ajándékválogatás:")
    print_basket(best)
