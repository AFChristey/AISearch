# Starting number of ants
population_size = num_cities
# Number of elite ants
elite_ants = num_cities
# Starting value for the constant applied to pheromone
alpha = 1
# Starting value for the constant applied to heuristic (distance)
beta = 3
# Starting evaporation factor
evaporation = 0.5

# Work out route length of the tour you input
def route_length(tour):
    current_distance = 0
    # Add distance from current tour to next tour and add to current_distance.
    # If last city in tour, find distance between last city and first city
    for i in range(num_cities):
        if i < num_cities-1:
            current_distance += dist_matrix[tour[i]][tour[i+1]]
        else:
            current_distance += dist_matrix[tour[i]][tour[0]]
    return current_distance

# Nearest neighbour algorithm:
def NN_algorithm():
    best_tour = []

    # Get a list of unused cities
    unused_cities = []
    for i in range(num_cities):
        unused_cities.append(i)

    # Start the tour at 0
    best_tour.append(0)
    unused_cities.remove(0)

    # While tour is not complete, add cities to the NN tour
    while len(unused_cities) != 0:
        # Pick a random city from unused cities
        random_value = random.choice(unused_cities)
        # Set best_distance and city to this random city
        best_distance = dist_matrix[best_tour[-1]][random_value]
        best_city = random_value
        # For each city not in unused cities, 
        # find its distance from the last city in the NN tour,
        # and find the best city.
        for i in range(num_cities):
            if i not in best_tour:
                if dist_matrix[best_tour[-1]][i] < best_distance:
                    best_distance = dist_matrix[best_tour[-1]][i]
                    best_city = i
        # Add this best city to the tour
        best_tour.append(best_city)
        # Remove this best city from the unused cities
        unused_cities.remove(best_city)
    
    # Return the tour formed from the Nearest Neighbour algorithm
    return best_tour

# Use the list of probabilities to find the next city in the tour
def use_probabilities(probabilities):
    # Pick a random number r between 0 and the total probability = 1
    r = random.uniform(0, 1)
    total = 0
    # for each probability calculate a running total,
    # as soon as the total is greater than r, return that city.
    # This ensures a city with higher probability has a higher chance of being picked.
    for city, probability in probabilities.items():
        total += probability
        if total >= r:
            return city
    # If total is never larger than r,
    # return the last city in the list of probabilities
    return list(probabilities.keys())[-1]

# Class of ant, store each ant in an object.
class Ant:
    # Each ant has its own tour attribute
    def __init__(self):
        self.tour = []

    # Find the probabilities for each possible city to help chose the next city for specific ant
    def choose_next_city(self, pheromone_matrix):

        # If ant has not visited a city, pick a random city from 0 to num_cities-1 as chosen_city
        if len(ants[self].tour) == 0:
            chosen_city = random.randint(0,num_cities-1)

        # If ant has already visited a city...
        else:
            total = 0
            probabilities = {}
            visited = set(ants[self].tour)  # set of visited cities for faster lookup
            curr_city = ants[self].tour[-1]
            # For each city not in the current ant's tour...
            for city in range(num_cities):
                if city not in visited:
                    # Find the current pheromone level from ants current city to this new city
                    pheromone = pheromone_matrix[curr_city][city]
                    # Find the distance from ants current city to this new city
                    distance = dist_matrix[curr_city][city]
                    # If distance 0, set to a small number
                    if distance == 0:
                        distance = 1e-8
                    # Set the heuristic
                    heuristic = 1 / distance
                    # Find the probability of the ant chosing this new city
                    probability = (pheromone ** alpha) * (heuristic ** beta)
                    # Add this probability with the new city to a list
                    probabilities[city] = probability
                    # Keep a recored of the total probability
                    total += probability
                # 9.5367431640625e-07
            # Find the final probabilities by dividing by total for each city
            probabilities = {city: probability / total for city, probability in probabilities.items()}
            # Use function to work out the city to chose from the probabilities
            chosen_city = use_probabilities(probabilities)

        # Add this chosen_city to the ants tour
        ants[self].tour.append(chosen_city)

    # Find the length of the ants tour
    def tour_length(self):
        current_distance = 0
        for i in range(num_cities):
            # For all of cities, except last one, 
            # find distance between this city and the next city in the ants tour
            if i < num_cities-1:
                current_distance += dist_matrix[ants[self].tour[i]][ants[self].tour[i+1]]
            # For last city in tour, find distance between this city and first city in tour
            else:
                current_distance += dist_matrix[ants[self].tour[i]][ants[self].tour[0]]
        return current_distance


# Find the length of the tour from the NN_algorithm function
route_NN = NN_algorithm()
route_length_NN = route_length(route_NN)
# Initialize the pheromone matrix with small values, 
# using the best tour distance from nearest neighbour algorithm
pheromone_matrix = [[(population_size / route_length_NN) for j in range(len(dist_matrix))] for i in range(len(dist_matrix))]


# Set best distance to a very high value
best_distance = route_length_NN * 100
best_tour = []

# Set timer to 0
t = 0

# While loop for main part of the code
checker = 0

start_time = time.time()
max_time = 57  # maximum allowed time in seconds

# Run code until reaches 57 seconds
while time.time() - start_time < max_time:
    ants = []
    total_distance = 0
    # Build solution for each ant by building a full trail
    for k in range(population_size):
        # Add ants to the ants list
        ants.append(Ant())
        for move in range(num_cities):
            Ant.choose_next_city(k, pheromone_matrix)

    # If no changes in a long time, stop evaporation
    if checker < 30:
        # Evaporate pheromone on edge by constant evaporation
        for i in range(len(pheromone_matrix)):
            for j in range(len(pheromone_matrix[i])):
                pheromone_matrix[i][j] *= evaporation

    # Find best tour and add pheromone to pheromone matrix/path for each of the ants created
    for k in range(population_size):
        # Set current tour_distance to be the tour length of the current ant
        tour_distance = Ant.tour_length(k)
        # If the tour_distance of this ant is better than the best distance,
        # replace this best with this tour
        if tour_distance < best_distance:
            checker = 0
            best_distance = tour_distance
            best_tour = ants[k].tour

        # Deposit more on better tours
        pheromone_deposit = 1 / tour_distance
        # Deposit on all edges of tour except last one
        for i in range(num_cities-1):
            pheromone_matrix[ants[k].tour[i]][ants[k].tour[i+1]] = pheromone_matrix[ants[k].tour[i]][ants[k].tour[i+1]] + pheromone_deposit
        # Deposit on last edge, which is last city to first city
        pheromone_matrix[ants[k].tour[num_cities-1]][ants[k].tour[0]] = pheromone_matrix[ants[k].tour[num_cities-1]][ants[k].tour[0]] + pheromone_deposit

    # Elite ants pheromone deposit
    for i in range(num_cities-1):
        pheromone_matrix[best_tour[i]][best_tour[i+1]] = pheromone_matrix[best_tour[i]][best_tour[i+1]] + (elite_ants * 1/best_distance)
    # Deposit on last edge, which is last city to first city
    pheromone_matrix[best_tour[num_cities-1]][best_tour[0]] = pheromone_matrix[best_tour[num_cities-1]][best_tour[0]] + (elite_ants * 1/best_distance)

    # Add to the timer
    t = t + 1
    # Add to the checker
    checker = checker + 1

# Set best tour to tour and distance of this tour to tour_length
tour = best_tour
tour_length = best_distance
