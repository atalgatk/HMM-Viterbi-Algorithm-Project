#external libraries used: sys, pandas, math, random, warnings
import sys
import pandas as pd
import math
import random
import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

def genDieNumbers(n):
    state = 'F' if random.randint(0, 1) == 0 else 'L'
    numbers = []
    states = [state]
    
    for i in range(n):
        if state == 'F':
            die_number = str(random.randint(1, 6))
        elif state == 'L':
            temp_number = random.uniform(0, 1)
            if temp_number < 1/10:
                die_number = '1'
            elif temp_number >= 1/10 and temp_number < 2/10:
                die_number = '2'
            elif temp_number >= 2/10 and temp_number < 3/10:
                die_number = '3'
            elif temp_number >= 3/10 and temp_number < 4/10:
                die_number = '4'
            elif temp_number >= 4/10 and temp_number < 5/10:
                die_number = '5'
            elif temp_number >= 5/10:
                die_number = '6'
                
        numbers.append(die_number)
            
        temp_state = random.uniform(0, 1)
        if state == 'F':
            state = 'F' if temp_state < 0.9 else 'L'
        elif state == 'L':
            state = 'L' if temp_state < 0.8 else 'F'
        
        states.append(state)
    
    return ''.join(numbers), ''.join(states[:-1])

# Helper function that uses the Viterbi algorithm to decode the sequence
# Builds and fills a table to find the most likely states
def decoding_table(numbers):
    p_f_table = {'1':1/6, '2':1/6, '3':1/6, '4':1/6, '5':1/6, '6':1/6}
    p_l_table = {'1':1/10, '2':1/10, '3':1/10, '4':1/10, '5':1/10, '6':1/2}
    p_ff = 0.90
    p_lf = 0.2
    p_fl = 0.10
    p_ll = 0.8
    
    table = pd.DataFrame(columns = list(numbers))
    table['States'] = ['F','L']
    table.set_index('States', inplace = True)
    table.iloc[0][0] =  {"prob": 0 + math.log(1/2, 2) + math.log(p_f_table[table.columns[0]], 2), "from": [0,0]}
    table.iloc[1][0] =  {"prob": 0 + math.log(1/2, 2) + math.log(p_l_table[table.columns[0]], 2),  "from": [0,0]}
    
    for column_idx in range(1,len(table.columns)):
        for state_idx in range(len(table.index)):
            if state_idx == 0:
                option1 = table.iloc[state_idx][column_idx-1]["prob"] + math.log(p_ff, 2) + math.log(p_f_table[table.columns[column_idx]], 2)
                option2 = table.iloc[state_idx+1][column_idx-1]["prob"] + math.log(p_lf, 2) + math.log(p_f_table[table.columns[column_idx]], 2)
                if option1 > option2:
                    table.iloc[state_idx][column_idx]  = {"prob": option1, "from": [state_idx, column_idx-1]}
                else:
                    table.iloc[state_idx][column_idx]  = {"prob": option2, "from": [state_idx+1, column_idx-1]}
            elif state_idx == 1:
                option1 = table.iloc[state_idx-1][column_idx-1]["prob"] + math.log(p_fl, 2) + math.log(p_l_table[table.columns[column_idx]], 2)
                option2 = table.iloc[state_idx][column_idx-1]["prob"] + math.log(p_ll, 2) + math.log(p_l_table[table.columns[column_idx]], 2)
                if option1 > option2:
                    table.iloc[state_idx][column_idx]  = {"prob": option1, "from": [state_idx-1, column_idx-1]}
                else:
                    table.iloc[state_idx][column_idx]  = {"prob": option2, "from": [state_idx, column_idx-1]}
    return table

# Helper function that backtracks from the highest value in the last column of the table
# Traces the most likely path back to the beginning of the sequence
def back_tracking(table):
    option1 = table.iloc[:, -1].iloc[0]
    option2 = table.iloc[:, -1].iloc[1]
    if option1["prob"] > option2["prob"]:
        start_from = option1["from"]
    else:
        start_from = option2["from"]
    state_idx, column_idx = start_from
    states = [[state_idx, column_idx]]
    
    while column_idx != 0:
        state_idx, column_idx = table.iloc[state_idx][column_idx]["from"]
        states.append([state_idx, column_idx])
        
    states.append([state_idx, column_idx])
    states = [sublist[0] for sublist in states]
    states = ['F' if state == 0 else 'L' if state == 1 else state for state in states]
    
    return ''.join(states)[::-1]

# Main decoding function that uses the helper functions to get the 
# final predicted states from the roll numbers
def decodeDies(numbers):
    table = decoding_table(numbers)
    predicted_states = back_tracking(table)
    return predicted_states

# calculates TP, TN, FP, FN numbers and calculates Accuracy and MCC scores based on these numbers
def get_accuracy_mcc(numbers, states, predicted_states):
    TP = sum(1 for x, y in zip(states, predicted_states) if x == 'F' and y == 'F')
    TN = sum(1 for x, y in zip(states, predicted_states) if x == 'L' and y == 'L')
    FP = sum(1 for x, y in zip(states, predicted_states) if x == "L" and y == "F")
    FN = sum(1 for x, y in zip(states, predicted_states) if x == "F" and y == "L")
    accuracy = (TP + TN) / (TP + TN + FP + FN)
    try:
        mcc = (TP * TN - FP * FN) / ((TP + FN) * (TP + FP) * (TN + FP) * (TN + FN))** 0.5
    except:
        mcc = -1
    return round(accuracy,2), round(mcc,2)

def write_file(file, content):
    with open(file, 'a') as f:   
        for line in content:   
            f.write(str(line))
            f.write('\n')
    return

if __name__ == "__main__":
    output_file = sys.argv[1]
    numbers, states = genDieNumbers(60)
    predicted_states = decodeDies(numbers)
    accuracy, mcc = get_accuracy_mcc (numbers, states, predicted_states)
    write_file(output_file, ["Rolls    " + numbers, "Die      " + states,  "Viterbi  " + predicted_states, "Accuracy: " + str(accuracy), "MCC: " + str(mcc), "  "])