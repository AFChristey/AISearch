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

# ENHANCEMENT
# Carry out a local search by removing a city,
# and inserting it randomly multiple times, 
# finding the one that gives the best result
def local_search(tour):
    # Pick a random number from 0 to num_cities-1
    random_number_1 = random.randint(0, num_cities-1)
    # Declare variable for best new tour
    best_new_tour = route_length(tour)
    intermediate_tour = tour.copy()
    end_tour = tour.copy()
    # Remove the element at random_number_1 index and store it in a variable
    removed_element = intermediate_tour.pop(random_number_1)
    # Repeat num_cities/2 times
    for i in range(round(num_cities/2)):
        function_new_tour = intermediate_tour.copy()
        # Pick a second random number
        random_number_2 = random.randint(0, num_cities-1)
        # Insert the removed tour at this random number
        function_new_tour.insert(random_number_2, removed_element)
        # Find the length of the new tour
        distance = route_length(function_new_tour)
        # If the length is lower than the current best, replace it 
        if distance < best_new_tour:
            best_new_tour = distance
            end_tour = function_new_tour.copy()
    # Return the best new tour
    return end_tour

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

        # ENHANCEMENT
    # Chose the next city for the scout ants
    def choose_next_city_scout(self, pheromone_matrix):
        
        # If ant has not visited a city, pick a random city from 0 to num_cities-1 as chosen_city
        if len(ants[self].tour) == 0:
            chosen_city = random.randint(0,num_cities-1)
        
        # If ant has already visited a city...
        else:
            total = 0
            probabilities = []
            visited = set(ants[self].tour)  # set of visited cities for faster lookup
            curr_city = ants[self].tour[-1]
            # For each city not in the current ant's tour...
            for city in range(num_cities):
                if city not in visited:
                    # Find the current pheromone level from ants current city to this new city
                    pheromone = pheromone_matrix[curr_city][city]
                    # Find the distance from ants current city to this new city
                    distance = dist_matrix[curr_city][city]
                    # If distance 0, set to a small number.
                    if distance == 0:
                        distance = 1e-8
                    # Set the heuristic
                    heuristic = 1 / distance
                    # Find the probability of the ant chosing this new city
                    probability = (pheromone ** alpha) * (heuristic ** beta)
                    # Add this probability with the new city to a list
                    probabilities.append((city, probability))
                    # Keep a recored of the total probability
                    total += probability
            # Find the final probabilities by dividing by total for each city
            probabilities = [(city, probability / total) for city, probability in probabilities]
            # Sort the probabilities from highest probability to lowest
            sorted_city_probabilities = sorted(probabilities, key=lambda x: x[1], reverse=True)
            # Pick the middle probability as the chosen_city
            number = (round(len(probabilities)/2))
            # If the length of the list of sorted probabilities is larger than number, pick the middle ciy
            if len(sorted_city_probabilities) > number:
                chosen_city = sorted_city_probabilities[number][0]
            # If the probability list only has 1 city in it, pick the last city from the list, which is the only city
            else:
                chosen_city = sorted_city_probabilities[-1][0]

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

# # ENHANCEMENT
# # Start pheromone matrix with some deposited on tour from best NN
# for i in range(num_cities-1):
#     pheromone_matrix[route_NN[i]][route_NN[i+1]] = pheromone_matrix[route_NN[i]][route_NN[i+1]] * 2
#     # Deposit on last edge, which is last city to first city
# pheromone_matrix[route_NN[num_cities-1]][route_NN[0]] = pheromone_matrix[route_NN[num_cities-1]][route_NN[0]] * 2

# Set best distance to a very high value
best_distance = route_length_NN * 100
best_tour = []

# Set timer to 0
t = 0

# While loop for main part of the code
checker = 0

start_time = time.time()
max_time = 57  # maximum allowed time in seconds

while time.time() - start_time < max_time:
    ants = []

    # ENHANCEMENT
    # Restart pheromone matrix if no improved tour after multiple iterations.
    if checker == 70:
        # Reset the checker (lower than 0 to allow exploration)
        checker = checker - 90
        # Reset the constant variables
        alpha = 1
        beta = 3
        evaporation = 0.5
        # Reset the pheromone matrix
        pheromone_matrix = [[(population_size / route_length_NN) for j in range(len(dist_matrix))] for i in range(len(dist_matrix))]

    # If no changes in a long time, stop evaporation
    if checker < 300:
        # Evaporate pheromone on edge by constant evaporation
        for i in range(len(pheromone_matrix)):
            for j in range(len(pheromone_matrix[i])):
                pheromone_matrix[i][j] *= evaporation

    # Build solution for first 96% of  ants by building a full trail
    for k in range(round(population_size*0.96)): 
        # Add ants to the ants list
        ants.append(Ant())
        for move in range(num_cities):
            Ant.choose_next_city(k, pheromone_matrix)

    # ENHANCEMENT
    # Last 4% of ants will act as scout ants, 
    # and for every 5th city they chose, they will pick the middle best city
    for k in range(round(population_size*0.96), population_size): 
        # Add ants to the ants list
        ants.append(Ant())
        count = 0
        # Every fifth city, chose middle best city, all else, pick as normal
        for move in range(num_cities):
            count += 1
            if count%10 == 0:
                Ant.choose_next_city_scout(k, pheromone_matrix)
            else:
                Ant.choose_next_city(k, pheromone_matrix)

    local_best_distance = route_length_NN * 100
    # Find best tour and add pheromone to pheromone matrix/path for each of the ants created
    for k in range(population_size):
        # Set current tour_distance to be the tour length of the current ant
        tour_distance = Ant.tour_length(k)
        
        # ENHANCEMENT
        # Carry out local search on the better tours
        if tour_distance < local_best_distance:
            current_tour = ants[k].tour
            new_tour = local_search(current_tour)
            # If local search tour is better, replace current ant tour with this one
            if route_length(new_tour) < tour_distance:
                ants[k].tour = new_tour
                tour_distance = route_length(new_tour)
            local_best_distance = tour_distance

        # If the tour_distance of this ant is better than the best distance,
        # replace this best with this tour
        if tour_distance < best_distance:
            current_tour = ants[k].tour
            
            # Carry out Lin_Kernighan on best tours
            current_tour = Lin_Kernighan(current_tour)

            # ENHANCEMENT
            # Carry out lots of local search on the best tours (ie if they are the best so far)
            new_tour = local_search(current_tour)
            for i in range(round(num_cities/2)):
                new_tour = local_search(new_tour)
            # If this new tour from local search is better than the original tour, replace it
            if route_length(new_tour) < tour_distance:
                ants[k].tour = new_tour
                tour_distance = route_length(new_tour)
            # Reset the checker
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

    # ENHANCEMENT
    # Decrease effect of pheromone and distance over time to allow more exploration
    if checker % 5 == 0 and checker != 0:
        if alpha > 0.6:
            alpha -= 0.05
        if beta > 1.5:
            beta -= 0.08
    # Reset the alpha and beta values when a better tour has been found
    if checker == 0:
        alpha = 1
        beta = 3

    # Add to the timer
    t = t + 1
    # Add to the checker
    checker = checker + 1

# Set best tour to tour and distance of this tour to tour_length
tour = best_tour
tour_length = best_distance
