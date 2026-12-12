import random
import math
import gundam
import pokemon
import digimon
import yugioh

class Customer():
    """
    __init__() -> Initializes attributes for a simulated customer.
    Income level determines how much they can pay for cards, buying power is 
    controlled by income, probability is the percentage chance a customer will
    buy a single card or booster box, affinity is their favored TCG to buy from.
    """
    def __init__(self,income_level,total_buying_power,selection_map,online):
        self.income_level = income_level
        self.single_buying_power = total_buying_power[0]
        self.booster_pack_buying_power = total_buying_power[4]
        self.booster_box_buying_power = 0
        self.probability_single = total_buying_power[1]
        self.probability_booster_box = total_buying_power[2]
        self.booster_box_buying_power = total_buying_power[3]
        self.affinity = ""
        self.online = online
        self.selection_map = selection_map #the map that will contain cards being sold etc...
        #The map is dict with tuples for keys
   
    """
    verify_stats() -> Prints customer attributes for verification/testing.
    """
    def verify_stats(self):
        print(f"income level:", {self.income_level[0]})
        print(f"single buying power:", {self.single_buying_power})
        print(f"booster pack buying power:", {self.booster_pack_buying_power})
        print(f"booster box buying power:", {self.booster_box_buying_power})
        print(f"probability singles:", {self.probability_single})
        print(f"probably booster box:", {self.probability_booster_box})
        print(f"affinity:", {self.affinity})
       
    """
    choice_degeneration() -> Based on a customer's income, returns a multiplier
    that affects the probability they will purchase single cards
    after purchasing a booster box.
    """ 
    def choice_degeneration(self):
        if self.income_level[0] >= 30000 and self.income_level[0] <= 50000:
            return .5

        elif self.income_level[0] >= 60000 and self.income_level[0] <= 80000:
            return .4

        elif self.income_level[0] >= 90000 and self.income_level[0] <= 150000:
            return .25

        else:
            return .2
    
    """
    affinity_singles_money() -> Based on a customer's affinity,
    returns the fixed cost for a single card.
    """
    def affinity_singles_money(self):
        if self.affinity == "pokemon":
            return 6.99
        elif self.affinity == "yugioh":
            return 2.99
        elif self.affinity == "gundam":
            return 4.99
        elif self.affinity == "digimon":
            return 4.99
   
    """
    within_range() -> When buying singles, 
    finding out if we are within 25% of the max budget.
    If a customer's single buying power is $100, card prices between $75 and $100 are within range.
    
    """
    def within_range(self,param):
        needle = False
        diff = self.single_buying_power - (self.single_buying_power * .25)
       
        if param >= diff and param <= self.single_buying_power:
            needle = True
       
        return needle
   
    """
    sliding_window() -> When a customer purchases single cards
    within their buying power, removes those cards from the selection map.
    """
    def sliding_window(self):     
        needle = False
        r = len(self.selection_map[self.affinity][4])
        m = (0 + r) // 2

        # Picks a selection of cards from random index
        l = random.randrange(0, m) if m > 0 else 0

        # The initial sum of card prices from the selected cards
        summation = sum(self.selection_map[self.affinity][4][l:m + 1])
       
        while l <= m and l >= 0:
            # If the sum of the cards is less than or equal to
            # the customer's buying power, makes the purchase
            if summation <= self.single_buying_power:
                needle = True

                # Removes the cards from selection map
                del self.selection_map[self.affinity][4][l:m + 1]
                break

            # If selection exceeds buying power, adjusts cards selected
            else:
                summation -=  self.selection_map[self.affinity][4][m]
                m -= 1
               
                if l - 1 >= 0:
                    summation -=  self.selection_map[self.affinity][4][l]
                    l -= 1
                    summation += self.selection_map[self.affinity][4][l]
                elif m < l:
                    break
           
        if summation < 0:
            summation = 0
       
        return (needle, summation)
                   
    """
    determine_affinity() -> Sets the weight for each TCG, which
    becomes the TCG each customer prefers.
    """  
    def determine_affinity(self):
        #yugioh,pokemon,digimon etc...
       
        weight = {
        "pokemon": 60.0,
        "yugioh": 25.0,
        "gundam": 10.0,
        "digimon": 5.0
        }
       
        rarities = list(weight.keys())
        weights = list(weight.values())
        affinity = random.choices(rarities, weights=weights, k=1)
        self.affinity = affinity[0]
        return self.affinity
   
    """
    selection() -> The process of the customer making purchases.
    """
    def selection(self):
        # Need affinity to shop
        self.determine_affinity()
       
        # Testing function to view each customer's attributes
        # self.verify_stats()
       
        # Buy booster boxes, singles, packs
        bought_booster_box = False
        bought_singles = False
        bought_boosterpack = False
       
        # Starts by checking booster boxes
        p = 100 - self.probability_booster_box
       
        weight = {
        "Buy": self.probability_booster_box,
        "Not Buy": p
        }
       
        rarities = list(weight.keys())
        weights = list(weight.values())
        choice = random.choices(rarities, weights=weights, k=1)
        # print(choice)
        profit = 0

        # In-person purchase
        if choice[0] == "Buy" and not self.online:
            # print("buying booster box")
            bought_booster_box = True
            self.selection_map[self.affinity][1] -= self.booster_box_buying_power
            profit = 120 * self.booster_box_buying_power

            # If inventory of the customer's preffered TCG runs out
            if self.selection_map[self.affinity][1] < 0:
                while self.selection_map[self.affinity][1] < 0:
                    profit -= 120
                    self.selection_map[self.affinity][1] += 1
           
       
        # Next, probe singles
        # If customer has purchased a booster box, their probability
        # to buy singles is affected by choice degradation.
        reduction = self.probability_single * self.choice_degeneration()
        new_probability = self.probability_single + reduction
       
        p = 100 - self.probability_single if not bought_booster_box else (100 - new_probability)
       
        weight = {
        "Buy": self.probability_single,
        "Not Buy": p
        }
       
        rarities = list(weight.keys())
        weights = list(weight.values())
        choice = random.choices(rarities, weights=weights, k=1)
        rng = random.randint(0, 1)

        #print(choice)
        if choice[0] == "Buy":
            # print("Buying singles")

            # Sorts single card prices list
            self.selection_map[self.affinity][4].sort()
            #print(f"rng is:", {rng})

            # Performs single card selection using binary search.
            # Finds cards within customer buying power.
            if rng == 0:
                l = 0
                r = len(self.selection_map[self.affinity][4]) - 1
           
                while l <= r:
                    m = (l + r) // 2
                    check = self.within_range(self.selection_map[self.affinity][4][m])
                    if self.selection_map[self.affinity][4][m] > self.single_buying_power:
                        r = m - 1

                    elif self.selection_map[self.affinity][4][m] < self.single_buying_power and check:
                        bought_singles = True
                        inc = self.selection_map[self.affinity][4].pop(m)
                        profit += inc
                        break

                    elif self.selection_map[self.affinity][4][m] < self.single_buying_power and not check:
                        l = m + 1

                    else:
                        bought_singles = True
                        inc = self.selection_map[self.affinity][4].pop(m)
                        profit += inc
                        break
            
            # The other choice where a customer can purchase multiple cards.
            else:
                # print("Buying multiple singles")
                perform_selection = self.sliding_window()
                bought_singles = perform_selection[0]
                profit += perform_selection[1]
       
        # Probe booster packs
        if not bought_booster_box and bought_singles and not self.online:
            # Re-use probability single if singles were
            # purchased but reduce booster packs that 
            # would be normally be bought by about 40%.
            p = 100 - self.probability_single
       
            weight = {
            "Buy": self.probability_single,
            "Not Buy": p
            }
       
            rarities = list(weight.keys())
            weights = list(weight.values())
            choice = random.choices(rarities, weights=weights, k=1)
           
            if choice[0] == "Buy":
                # print("Buying booster packs")
                calc = math.floor(self.booster_pack_buying_power * .4)
                reduced_bought_packs = self.booster_pack_buying_power - calc
                self.selection_map[self.affinity][2] -= reduced_bought_packs
                profit += (self.affinity_singles_money() * reduced_bought_packs)
               
                while self.selection_map[self.affinity][2] < 0:
                    if self.selection_map[self.affinity][2] < 0:
                        self.selection_map[self.affinity][2] += 1
                        profit -= self.affinity_singles_money()
        
        # Buys booster packs if singles or boxes were not purchased.
        elif not bought_booster_box and not bought_singles and not self.online:
            # Proceed as usual
            #p = 100 - self.probability_single
       
            #weight = {
            #"Buy": self.probability_single,
            #"Not Buy": p
            #}
       
            #rarities = list(weight.keys())
            #weights = list(weight.values())
            #choice = random.choices(rarities, weights=weights, k=1)
           
            #if choice[0] == "Buy":
                # print("Buying booster packs")
                # print(self.selection_map[self.affinity][2])
                profit += (self.affinity_singles_money() * self.booster_pack_buying_power)
                self.selection_map[self.affinity][2] -= self.booster_pack_buying_power
               
                while self.selection_map[self.affinity][2] < 0:
                    if self.selection_map[self.affinity][2] < 0:
                        self.selection_map[self.affinity][2] += 1
                        profit -= self.affinity_singles_money()
              
        return profit

"""
input_validation_int() -> Validates user input to ensure non-negative, whole integers.
"""
def input_validation_int(user_input: str):
    while True:
        number = input(user_input).strip()

        try:
            number = int(number)

        except ValueError:
            print("Input must be a valid integer.\n")
            continue

        if number < 0:
            print("Integer must be non-negative.\n")
            continue

        return number

"""
input_validation_percentage() -> Validates user input so integers are a 
percentage between 0 and 100.
"""
def input_validation_percentage(user_input: str):
    while True:
        number = input(user_input).strip()

        try:
            number = int(number)

        except ValueError:
            print("Input must be a valid integer.\n")
            continue

        if number < 0 or number > 100:
            print("% must be between 0 and 100.\n")
            continue

        return number

"""
inputt_validation_bool() -> Validates user input to 
ensure only 'y' or 'n' is accepted.
"""
def input_validation_bool(user_input: str):
    while True:
        choice = input(user_input).strip().lower()

        if choice == "y":
            return True

        if choice == "n":
            return False

        print("Input must be 'y' or 'n'.\n")

"""
value_interp() -> Interpolation to randomize 
the values of single card prices for each TCG.
"""
def value_interp(selection_map):
    for key in selection_map.keys():
        index = 0

        for vals in selection_map[key][4]:
            determine_plus_minus = random.randint(0,2)
            percentage_inc_dec = random.randint(1,20)

            if determine_plus_minus == 0:
                selection_map[key][4][index] = vals

            elif determine_plus_minus == 1:
                selection_map[key][4][index] += (vals * (percentage_inc_dec/100))

            else:
                selection_map[key][4][index] -= (vals * (percentage_inc_dec/100))
           
            index += 1
               
"""
create_customer() -> The process of creating an individual 
customer, their income, and their buying power.
"""
def create_customer():
    single_buying_power = 0
    booster_pack_buying_power = 0
    booster_box_buying_power = 0
   
    weight = {
        30000: 10.0,
        40000: 20.0,
        50000:29.0,
        60000:12.0,
        70000: 10.0,
        80000: 8.0,
        90000: 6.5,
        100000: 3,
        150000: 1.0,
        200000:.5
    }
   
    rarities = list(weight.keys())
    weights = list(weight.values())
    income = random.choices(rarities, weights=weights, k=1)
   
    # Buying power based on income (probability). For single buy power, 
    # the first parameter is  the most money they are willing
    # to spend. Probability variables are percentages.
    total_buying_power = ()
    if income[0] >= 30000 and income[0] <= 50000:
        booster_pack_buying_power = random.randrange(1, 2)
        booster_box_buying_power = 1
        probability_booster_box = 5
        probability_single = random.randrange(10, 20)
        single_buying_power = 5
        total_buying_power = (single_buying_power, probability_single, probability_booster_box, booster_box_buying_power,
        booster_pack_buying_power, income)

    elif income[0] >= 60000 and income[0] <= 80000:
        booster_pack_buying_power = random.randrange(2, 4)
        booster_box_buying_power = 1
        probability_booster_box = 10
        probability_single = random.randrange(15, 25)
        single_buying_power = 20
        total_buying_power = (single_buying_power, probability_single,probability_booster_box,booster_box_buying_power,
        booster_pack_buying_power, income)

    elif income[0] >= 90000 and income[0] <= 150000:
        booster_pack_buying_power = random.randrange(4, 6)
        booster_box_buying_power =  random.randrange(1, 2)
        probability_booster_box = 15
        probability_single = random.randrange(20, 30)
        single_buying_power = 100
        total_buying_power = (single_buying_power, probability_single,probability_booster_box,booster_box_buying_power,
        booster_pack_buying_power, income)

    elif income[0] >= 200000:
        booster_pack_buying_power = random.randrange(6, 8)
        booster_box_buying_power =  random.randrange(1, 3)
        probability_booster_box = 15
        probability_single = random.randrange(30, 40)
        single_buying_power = 500
        total_buying_power = (single_buying_power, probability_single,probability_booster_box,booster_box_buying_power,
        booster_pack_buying_power, income)
   
    # print(f"Income is:", {income[0]})
    return total_buying_power

if __name__ == "__main__":
    budget = input_validation_int("Enter your budget: ")

    while True:
        cust_min = input_validation_int("Minimum amount of customers per month? ")
        cust_max = input_validation_int("Maximum amount of customers per month? ")

        if cust_max >= cust_min:
            break

        print("Maximum customers must be greater than or equal to minimum customers.\n")

    salary = input_validation_int("Salary for the month? ")

    # Online customers only, so no monthly rent.
    online_bool = input_validation_bool("Online mode only? (y/n): ")

    # Budget allocation for percentage_arr, which dictates how much of the budget is 
    # split for each TCG, it does not need to add up to 100.
    digimon_alloc_in = input_validation_percentage("Budget allocation for Digimon? ")
    pokemon_alloc_in = input_validation_percentage("Budget allocation for Pokemon? ")
    gundam_alloc_in = input_validation_percentage("Budget allocation for Gundam? ")
    ygo_alloc_in = input_validation_percentage("Budget allocation for Yu-Gi-Oh? ")

    pokemon_alloc = (pokemon_alloc_in / 100)
    gundam_alloc = (gundam_alloc_in / 100)
    digimon_alloc = (digimon_alloc_in / 100)
    ygo_alloc = (ygo_alloc_in / 100)

    rent = 0
    if not online_bool:
      rent = input_validation_int("Enter your rent: ")

    digimon_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Digimon? ")
    pokemon_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Pokemon? ")
    gundam_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Gundam? ")
    ygo_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Yu-Gi-Oh? ")

    digimon_booster_box_divide = (digimon_booster_box_divide_in / 100)
    pokemon_booster_box_divide = (pokemon_booster_box_divide_in / 100)
    gundam_booster_box_divide = (gundam_booster_box_divide_in / 100)
    ygo_booster_box_divide = (ygo_booster_box_divide_in / 100)

    digimon_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Digimon from remaining booster boxes? ")
    pokemon_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Pokemon from remaining booster boxes? ")
    gundam_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Gundam from remaining booster boxes? ")
    ygo_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Yu-Gi-Oh from remaining booster boxes? ")

    digimon_booster_pack_divide = (digimon_booster_pack_divide_in) / 100
    pokemon_booster_pack_divide = (pokemon_booster_pack_divide_in) / 100
    gundam_booster_pack_divide = (gundam_booster_pack_divide_in) / 100
    ygo_booster_pack_divide = (ygo_booster_pack_divide_in)/ 100
   
    selection_map = {"pokemon":[], "yugioh":[],
    "gundam":[], "digimon":[]
    }
   
    i = 0
    k = 0
    profit = 0
    first_derivative = 0
    second_derivative = 0
    prev_profit = 0
    prev_derivative = 0

    # Percentages assigned to each TCG for our budget.
    percentage_arr = [pokemon_alloc,gundam_alloc,digimon_alloc,ygo_alloc]
    budget_arr = []
   
    while budget > 0:
        profit = 0
        budget_arr.clear()
        sub_budget = 0

        for j in percentage_arr:
            budget_arr.append(j * budget)
            print(j * budget)
            sub_budget += (j * budget)

        budget -= sub_budget
        print(f"current budget:", {budget})

        if budget < 0:
            print("went over budget")
            break
       
        pokemon_sim = pokemon.PokemonTCGSimulator(0.00, budget_arr[0],pokemon_booster_box_divide,pokemon_booster_pack_divide).open_numbered_packs()
        gundam_sim = gundam.GundamTCGSimulator(0.00, budget_arr[1],gundam_booster_box_divide,gundam_booster_pack_divide).open_numbered_packs()
        digimon_sim = digimon.DigimonTCGSimulator(0.0, budget_arr[2],digimon_booster_box_divide,digimon_booster_pack_divide).open_numbered_packs()
        ygo_sim = yugioh.YugiohTCGSimulator(0.0, budget_arr[3],ygo_booster_box_divide,ygo_booster_pack_divide).open_numbered_packs()
        sim_container = [pokemon_sim,gundam_sim,digimon_sim,ygo_sim]
       
        if k == 0:
            selection_map = {"pokemon": pokemon_sim,
                "yugioh": ygo_sim,
                "gundam": gundam_sim,
                "digimon": digimon_sim
            }

        else:
            l = 0
            for j in selection_map.values():
                # The third index is the left over budget.
                j[0] += sim_container[l][0]
                j[1] += sim_container[l][1]
                j[2] += sim_container[l][2]
                j[4] += sim_container[l][4]
               
                l += 1
       
        # Creation of customers
        people = random.randint(cust_min, cust_max)
        online_custs = 0

        #print("before interp")

        #for tcg in selection_map.values():
           # print(tcg)

        #print("after interp")

        # Randomize online user distribution, 33%, 25%, 20%, etc.
        value_interp(selection_map)
        
        mod = random.randint(3, 7)
        print(f"Mod is:", {mod})
        while i < people:
            online = False
       
            if i % mod == 0:
                online_custs += 1
                online = True
           
            cust_params = create_customer()
            customer = Customer(cust_params[5],cust_params,selection_map,online)
            res = customer.selection()
            profit += res
            i += 1
       
        i = 0
        k += 1

        for tcg in selection_map.values():
            print(tcg)
        
        # Takes leftover budget from each TCG and adds it back to the main budget.
        for j in selection_map.values():
            budget += j[3]
        
        print("|-|")
        print(f"Total Customers: ", {people})
        print(f"Online Customers: ", {online_custs})
        print(f"Money earned:",{profit})

        # Add the profit to current budget.
        budget += profit

        # Rent money
        if not online_bool:
            budget -= rent
       
        # Collection salary
        budget -= salary
        print(f"Remaining budget: ", {budget})
        operational_cost = profit - (salary + rent)

        if operational_cost < 0:
            print(f"You are currently operating in the negative by:", {operational_cost})

        else:
            print(f"You are currently operating in the positive by:", {operational_cost})
        
        # First month of business to be used as a baseline.
        if k == 1:
            prev_profit = profit

        # Second month used for comparison and calculate the first derivative.
        elif k == 2:
            first_derivative = profit -  prev_profit
            prev_profit = profit
            prev_derivative = first_derivative

            if first_derivative > 0:
                print(f"The business is trending upward. Calculated rate of change is:",{first_derivative})

            elif first_derivative == 0:
                print(f"The business is static. Calculated rate of change is:",{first_derivative})

            else:
                print(f"The business is trending downward and you are losing money. Calculated rate of change is:",{first_derivative})
        
        # Calculates second derivative to measure business growth.
        elif k >= 3:
            first_derivative = profit -  prev_profit
            second_derivative = first_derivative - prev_derivative
            prev_derivative = first_derivative
            prev_profit = profit

            if first_derivative > 0:
                print(f"The business is trending upward. Calculated rate of change is:",{first_derivative})

            elif first_derivative == 0:
                print(f"The business is static. Calculated rate of change is:",{first_derivative})

            else:
                print(f"The business is trending downward and you will lose money. Calculated rate of change is:",{first_derivative})

            if second_derivative > 0:
                print(f"The rate of change is improving. Calculated changing rate is:",{second_derivative})

            elif second_derivative == 0:
                print(f"The change of rate is satic. Calculated rate of change is:",{second_derivative})

            else:
                print(f"The rate of change is negative. Calculated rate of change is:",{second_derivative})
        
        # Option to change parameters mid-simulation.
        changes = input_validation_bool("Would you like to make changes? (y/n): ")

        if changes == True:
            salary = input_validation_int("Salary for the month? ")

            # Option to switch to online-only mode or in-person mode.
            online_bool = input_validation_bool("Online mode only? (y/n): ")
            
            if not online_bool:
                rent = input_validation_int("Enter your rent: ")
            
            else:
                rent = 0

            while True:
                cust_min = input_validation_int("Minimum amount of customers per month? ")
                cust_max = input_validation_int("Maximum amount of customers per month? ")

                if cust_max >= cust_min:
                    break

                print("Maximum customers must be greater than or equal to minimum customers.\n")
            
            digimon_alloc_in = input_validation_percentage("Budget allocation for Digimon? ")
            pokemon_alloc_in = input_validation_percentage("Budget allocation for Pokemon? ")
            gundam_alloc_in = input_validation_percentage("Budget allocation for Gundam? ")
            ygo_alloc_in = input_validation_percentage("Budget allocation for Yu-Gi-Oh? ")

            pokemon_alloc = (pokemon_alloc_in) / 100
            gundam_alloc = (gundam_alloc_in) / 100
            digimon_alloc = (digimon_alloc_in) / 100
            ygo_alloc = (ygo_alloc_in) / 100

            digimon_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Digimon? ")
            pokemon_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Pokemon? ")
            gundam_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Gundam? ")
            ygo_booster_box_divide_in = input_validation_percentage("% of booster boxes you want to sell for Yu-Gi-Oh? ")
    
            digimon_booster_box_divide = (digimon_booster_box_divide_in) / 100
            pokemon_booster_box_divide = (pokemon_booster_box_divide_in) / 100
            gundam_booster_box_divide = (gundam_booster_box_divide_in) / 100
            ygo_booster_box_divide = (ygo_booster_box_divide_in)/ 100

            digimon_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Digimon from remaining booster boxes? ")
            pokemon_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Pokemon from remaining booster boxes? ")
            gundam_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Gundam from remaining booster boxes? ")
            ygo_booster_pack_divide_in = input_validation_percentage("% of booster packs you want to sell for Yu-Gi-Oh from remaining booster boxes? ")

            digimon_booster_pack_divide = (digimon_booster_pack_divide_in) / 100
            pokemon_booster_pack_divide = (pokemon_booster_pack_divide_in) / 100
            gundam_booster_pack_divide = (gundam_booster_pack_divide_in) / 100
            ygo_booster_pack_divide = (ygo_booster_pack_divide_in)/ 100

            percentage_arr = [pokemon_alloc,gundam_alloc,digimon_alloc,ygo_alloc]

    print(f"Business survived:",{k}," months")
