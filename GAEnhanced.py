# Size of the population
population_size = num_cities

# ENHANCEMENT (part of)
# Nearest Neighbour algorithm to find the best tour
def NN_algorithm():
    best_tour = []
    unused_cities = []
    # Form list of all cities
    for i in range(num_cities):
        unused_cities.append(i)
    # Start the NN tour at 0
    best_tour.append(0)
    # Remove this starting tour from unused cities
    unused_cities.remove(0)
    # While the tour is not complete
    while len(unused_cities) != 0:
        # Pick a random city
        random_value = random.choice(unused_cities)
        # Find its distance
        best_distance = dist_matrix[best_tour[-1]][random_value]
        best_city = random_value
        # For all the cities not in the NN tour currently,
        # pick the best city whos distance from the last city in the tour
        # is lowest
        for i in range(num_cities):
            if i not in best_tour:
                if dist_matrix[best_tour[-1]][i] < best_distance:
                    best_distance = dist_matrix[best_tour[-1]][i]
                    best_city = i
        # Add this city to the NN tour
        best_tour.append(best_city)
        # Remove this city from the unused cities list
        unused_cities.remove(best_city)
    # Return the NN tour
    return best_tour

# Randomly generated initial population
def random_population():
    random_tours = []
    # For each individual
    for i in range(population_size):
        # Create tour which is just 1 till num_cities
        tour = list(range(num_cities))
        # Shuffle this tour to achieve random tours
        random.shuffle(tour)
        # Add this to the initial population (random_tours)
        random_tours.append(tour)

    # # ENHANCEMENT
    # # Start population with some individuals being from NN
    # num_to_remove = round(len(random_tours) * 0.2)
    # random_tours = random_tours[:-num_to_remove]
    # NN_tour = NN_algorithm()
    # for i in range(round(population_size * 0.2)):
    #     random_tours.append(NN_tour)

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

# Work out route_length of the tour you input
def route_length(tour):
    current_distance = 0
    for i in range(num_cities):
        if i < num_cities-1:
            current_distance += dist_matrix[tour[i]][tour[i+1]]
        else:
            current_distance += dist_matrix[tour[i]][tour[0]]
    return current_distance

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

# ENHANCEMENT
# Function to form a valid tour by removing repeats,
# and replacing with unused cities
# Forms two tours, picks the best one
def form_valid_tour(child, template):
    # Find unused cities in the child tour using template
    unused_cities = []
    for number in template:
        if number not in child:
            unused_cities.append(number)

    newchild1 = []
    count = 0
    # Update child1; change repeated cities for unused cities to form a valid tour
    for city in child:
        if city not in newchild1:
            newchild1.append(city)
        else:
            newchild1.append(unused_cities[count])
            count += 1

    newchild2 = []
    count = 0
    # Update child2; change repeated cities for unused cities to form a valid tour
    for city in child:
        if city not in newchild2:
            newchild2.append(city)
        else:
            newchild2.append(unused_cities[-count])
            count += 1

    # Find the better of the children and return that
    if route_length(newchild1) < route_length(newchild2):
        return newchild1
    else:
        return newchild2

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

    # Return both children
    return newchild1, newchild2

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

# ENHANCEMENT
# Function to apply Lin-Kernighan to tour
def Lin_Kernighan(tour):
    # Initialize the best tour found so far
    best_tour_LK = tour
    best_distance_LK = route_length(tour)

    # Try all possible 2-opt moves - switching two cities and seeing if it improves distance
    for i in range(1, num_cities-2):
        for j in range(i+1, num_cities):
            tour[i], tour[j] = tour[j], tour[i]
            current_length = route_length(tour)
            if current_length < best_distance_LK:
                best_tour_LK = tour
                best_distance_LK = current_length
            else:
                tour[i], tour[j] = tour[j], tour[i]
    # Return the new tour
    return best_tour_LK

# ENHANCEMENT
# For bottom (worst) tours in population,
# replace each 5th index by every 4th index's nearest neighbour
def partial_NN(tour):
    for i in range(len(tour)):
        if i != 0 and i % 5 == 0:
            previous_city = tour[i-1]
            best_distance = dist_matrix[tour[i-1]][tour[i]]
            new_city = tour[i]
            # For cities (that isnt the previous city in the tour),
            # find the city that gives the smallest distance to the previous tour
            for n in range(num_cities):
                if n != previous_city:
                    if dist_matrix[previous_city][n] < best_distance:
                        best_distance = dist_matrix[previous_city][n]
                        new_city = n
            # Set this best city to the adjacent index to the previous tour
            tour[i] = new_city
    # Create list from 0 to num_cities to act as a template
    template = []
    for i in range(num_cities):
        template.append(i)
    # Use template and new tour to form a valid tour
    new_tour = form_valid_tour(tour, template)
    # Return the new tour
    return new_tour

# ENHANCEMENT
# Carry out local search on the input tour by removing a random city
# and putting it back randomly in the tour multiple times to see if improvement in distance
def local_search(tour):
    # Pick random number
    random_number_1 = random.randint(0, num_cities-1)
    # Set best_new_tour variable
    best_new_tour = route_length(tour)
    intermediate_tour = tour.copy()
    end_tour = tour.copy()
    # Remove the element at random_number_1 index and store it in a variable
    removed_element = intermediate_tour.pop(random_number_1)
    # Repeat half the number of cities times
    for i in range(round(num_cities/2)):
        function_new_tour = intermediate_tour.copy()
        # Pick random second index to insert removed city into
        random_number_2 = random.randint(0, num_cities-1)
        # Insert city
        function_new_tour.insert(random_number_2, removed_element)
        # Find distance of new tour
        distance = route_length(function_new_tour)
        # If the distance is less than current best, replace best_new_tour with this tour
        if distance < best_new_tour:
            best_new_tour = distance
            end_tour = function_new_tour.copy()
    # Return the final best tour
    return end_tour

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
        
        # Create offspring/childred betweeen X and Y individuals
        newchild1, newchild2 = create_offspring(individualX, individualY)

        # Probability for mutation:
        # Generate a random probability between 0 and 1
        probability = random.random()
        # If the probability is less than 0.01, mutate the newchild1
        if probability < 0.01:
            newchild1 = mutate(newchild1)
        # If the probability is between 0.01-0.02 mutate newchild2
        elif probability < 0.02:
            newchild2 = mutate(newchild2)

        # Update the new population with the newchildren
        new_population.append(newchild1)
        new_population.append(newchild2)

    # ENHANCEMENT
    # Evaluate the fitness of each tour in the population
    fitness_values = [route_length(tour) for tour in new_population]
    # Sort the population by fitness value (length of tour)
    sorted_population = [tour for _, tour in sorted(zip(fitness_values, new_population))]
    # Remove bottom half of new_population
    sorted_population = sorted_population[:len(sorted_population)//2]

    # ENHANCEMENT
    # Carry out Lin_Kernighan to best city
    best_after_lk = Lin_Kernighan(sorted_population[0])
    sorted_population[0] = best_after_lk

    # ENHANCEMENT
    # Mutate bottom 20%
    num_to_take = int(population_size * 0.2)
    bottom_subset = sorted_population[-num_to_take:]
    new_population = sorted_population[:-num_to_take]
    # Add mutated tours back to population
    for tour in bottom_subset:
        mutated_tour = mutate(tour)
        new_population.append(mutated_tour)
    
    # ENHANCEMENT
    # PARTIAL NN ON BOTTOM 20%
    num_to_take = int(population_size * 0.2)
    bottom_subset = new_population[-num_to_take:]
    new_population = new_population[:-num_to_take]
    # Add partial NN tours back to population
    for tour in bottom_subset:
        mutated_tour = partial_NN(tour)
        new_population.append(mutated_tour)

    # ENHANCEMENT
    # Local search on original top 10%:
    num_to_take = int(population_size*0.10)
    top_subset = new_population[:num_to_take][::-1]
    new_population = new_population[num_to_take:]
    for tour in top_subset:
        mutated_tour = tour
        # Carry out local search multiple times on each tour
        for i in range(round(num_cities/3)):
            mutated_tour = local_search(mutated_tour)
        # Add each new tour to population
        new_population.append(mutated_tour)
    
    # Find best tour from this new population
    # Speed it up by just taking first one since sorted already- no since mutated after sorting
    fittest_individual, best_distance = best_tour(new_population)

    # Return the best new tour with its best distance, and the new population
    return fittest_individual, best_distance, new_population

# Initialize a population
population = random_population()
# Initialize the fittest individual using the best tour form this random population
fittest_individual, best_distance = best_tour(population)
NN_tour = NN_algorithm()

# Initialize the overall best distance to be best distance of this random population
overall_best_distance = best_distance
count = 0

start_time = time.time()
max_time = 57  # maximum allowed time in seconds
# While loop that runs for 57 seconds
while time.time() - start_time < max_time:
    # Find the fittest individual from the new_population
    fittest_individual, best_distance, new_population = repeated(population)
    # Set the current population to be the new population
    population = new_population
    # If the best distance from the new population
    # is less than the overall best, set overall best to best
    if best_distance < overall_best_distance:
        count = 0
        overall_best_distance = best_distance
        overall_fittest_individual = fittest_individual
    count += 1
    # ENHANCEMENT
    # Restart the population (back to random) if no improvement,
    # to best tour after 70 iterations
    if count > 70:
        # Restart count lower to allow more time for exploration 
        count = count - 90
        population = random_population()
        
# Set fittest individual to tour and distance of this tour to tour_length
tour = overall_fittest_individual
tour_length = overall_best_distance
