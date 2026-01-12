# Size of the population
population_size = num_cities

# Randomly generated initial population
def random_population():
    random_tours = []
    # For each individual
    for i in range(population_size):
        # Create tour which is just 1 till num_cities
        tour = list(range(num_cities))
        # Shuffle this tour to achieve random tours
        random.shuffle(tour)
        # Add this random tour to the initial population (random_tours)
        random_tours.append(tour)
    # Return the random population
    return random_tours

# Find distances of each tour in population
def find_distances(population):
    # Define a function to compute the distance of a single tour
    def compute_tour_distance(tour):
        distance = 0
        for i in range(num_cities):
            next_city = (i + 1) % num_cities
            distance += dist_matrix[tour[i]][tour[next_city]]
        return distance
    
    # Use map to apply the compute_tour_distance function to each tour in the population
    tour_distances = list(map(compute_tour_distance, population))

    # Return the list of tour_distances
    return tour_distances

# Implement roulette weel
def roulette_wheel(population, tour_distances):
    inverted_tour_distances = []
    # Make list of inverted tour distances
    for i in tour_distances:
        inverted_tour_distances.append(1/i)
    # Find the inverted tour distances total
    inverted_total_distance = sum(inverted_tour_distances)
    cumulative = []
    total = 0
    # Create a list that is the cumulative of the inverted tour distances
    for distance in inverted_tour_distances:
        total += distance
        cumulative.append(total/inverted_total_distance)
    
    # Pick random number between 0 and 1
    random_num = random.uniform(0,1)
    # Select the solution whose cumulative fitness is the first value greater than or equal
    # to the random number.
    for i in range(len(population)):
        if random_num <= cumulative[i]:
            individual = population[i]
            index = i
            break
    # Return the chosen tour and its index in the population
    return individual, index

def form_valid_tour(child, template):
    # Find unused cities in the child tour using template
    unused_cities = []
    for number in template:
        if number not in child:
            unused_cities.append(number)

    newchild = []
    count = 0
    # Update child1; change repeated cities for unused cities to form a valid tour
    for city in child:
        if city not in newchild:
            newchild.append(city)
        else:
            newchild.append(unused_cities[count])
            count += 1

    return newchild

# Work out route_length of the tour you input
def route_length(tour):
    current_distance = 0
    for i in range(num_cities):
        if i < num_cities-1:
            current_distance += dist_matrix[tour[i]][tour[i+1]]
        else:
            current_distance += dist_matrix[tour[i]][tour[0]]
    return current_distance

# Carry out point crossover to form child individual
def create_offspring(individualX, individualY):
    child1 = []
    child2 = []
    # Point crossover
    # Pick a random index from the individual. 
    random_index = random.randint(0,num_cities)

    # Form child number 1 from crossover
    for i in range(random_index):
        child1.append(individualX[i])
    for i in range(random_index, num_cities):
        child1.append(individualY[i])

    # Form child number 2 from crossover
    for i in range(random_index):
        child2.append(individualY[i])
    for i in range(random_index, num_cities):
        child2.append(individualX[i])

    # Create list from 0 to num_cities to act as a template
    template = []
    for i in range(num_cities):
        template.append(i)

    # Form valid tours for each child
    newchild1 = form_valid_tour(child1, template)
    newchild2 = form_valid_tour(child2, template)

    # Return the better child
    if route_length(newchild1) < route_length(newchild2):
        return newchild1
    else:
        return newchild2


# Mutate child by switching two adjacent cities in the tour
def mutate(newchild):
    # Pick a random number (ignores the last city in the tour, because want to switch adjacent)
    random_num = random.randint(0,num_cities-2)
    # Find the adjacent city of  random number index and set to number
    number = newchild[random_num + 1]
    # Replace newchilds adjacent city with the randum number index city
    newchild[random_num + 1] = newchild[random_num]
    # Set the random number index city to the adjacent city
    newchild[random_num] = number
    # Return this mutated new chilc
    return newchild

# Find the best tour of the population
def best_tour(new_population):
    # Find the distances of all the individuals in the population
    tour_distances = find_distances(new_population)
    # Set the best distance of the population to be the first distance
    best_distance = tour_distances[0]
    fittest_individual = []
    # For each tour distance, if distance is less than best, 
    # set best to that distance and fittest_individal to that distance's tour
    for i in range(len(tour_distances)):
        if tour_distances[i] < best_distance:
            best_distance = tour_distances[i]
            fittest_individual = new_population[i]

    # Return this fittest individual and its best distance
    return fittest_individual, best_distance

# Find new population and best indiviudal from new population
def repeated(population):
    new_population = []
    # Make a new population with the same number of individuals as the original
    # Find tour_distances of the current population (to be used in roulette wheel)
    tour_distances = find_distances(population)

    for i in range(len(population)):
        # Pick individual X with more chance of being picked if distance is smaller
        individualX, index = roulette_wheel(population, tour_distances)
        # Remove X from population, tour_distances and total_distance, 
        # so roulette wheel doesnt pick it again
        updated_population = population.copy()
        updated_tour_distances = tour_distances.copy()
        del updated_population[index]
        del updated_tour_distances[index]

        # Pick individual Y with updated population, tour_distances and total_distance
        individualY, index = roulette_wheel(updated_population, updated_tour_distances)

        # Create offspring/child betweeen X and Y individuals
        newchild = create_offspring(individualX, individualY)

        # Probability for mutation:
        # Generate a random probability between 0 and 1
        probability = random.random()
        # If the probability is less than 0.01, mutate the newchild
        if probability < 0.01:
            newchild = mutate(newchild)
        # Update the new population with the newchild
        new_population.append(newchild)

    # Find best tour from this new population
    fittest_individual, best_distance = best_tour(new_population)

    return fittest_individual, best_distance, new_population

# Initialize a population
population = random_population()
# Initialize the fittest individual using the best tour form this random population
fittest_individual, best_distance = best_tour(population)

# Initialize the overall best distance to be best distance of this random population
overall_best_distance = best_distance
# Set counter
count = 0
start_time = time.time()
max_time = 57  # maximum allowed time in seconds
# While loop
while time.time() - start_time < max_time:
    # Find the fittest individual from the new_population
    fittest_individual, best_distance, new_population = repeated(population)
    # Set the current population to be the new population
    population = new_population
    # If the best distance from the new population
    # is less than the overall best, set overall best to best
    if best_distance < overall_best_distance:
        overall_best_distance = best_distance
        overall_fittest_individual = fittest_individual

# Set fittest individual to tour and distance of this tour to tour_length
tour = fittest_individual
tour_length = best_distance


