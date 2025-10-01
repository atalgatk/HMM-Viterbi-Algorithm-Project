#external libraries used: sys, matplotlib, warnings
import sys
from viterbi import genDieNumbers, decodeDies, get_accuracy_mcc
import matplotlib.pyplot as plt
import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

# function to build plots to show the relationship between (i) size and accuracy and (ii) size and MCC 
def draw_graphs(all_n, all_accuracy, all_mcc):
    plt.plot(all_n, all_accuracy)
    plt.xlabel("Size")
    plt.ylabel("Accuracy")
    plt.title("Relationship between Size and Accuracy")
    plt.savefig('accuracy_size_graph.png')
    plt.clf()  
    
    plt.plot(all_n, all_mcc)
    plt.xlabel("Size")
    plt.ylabel("MCC")
    plt.title("Relationship between Size and MCC")
    plt.savefig('mcc_size_graph.png')
    return

# Uses functions from viterbi.py to create 10 random sequences for each size n
# Finds the average accuracy and MCC for those 10 runs
# n goes from 100 to 2000, increasing by 100 each time
def evaluate_viterbi_algorithm():
    output_file = sys.argv[1]
    all_n = []
    all_accuracy = []
    all_mcc = []

    with open(output_file, 'a') as f:
        f.write("Evaluation Results:\n")

    for n in range(100, 2001, 100):
        total_accuracy = 0
        total_mcc = 0

        for _ in range(10):
            numbers, states = genDieNumbers(n)
            predicted_states = decodeDies(numbers)
            accuracy, mcc = get_accuracy_mcc(numbers, states, predicted_states)
            total_accuracy += accuracy
            total_mcc += mcc

        avg_accuracy = total_accuracy / 10
        avg_mcc = total_mcc / 10

        with open(output_file, 'a') as f:
            f.write(f"Input size: {n}\n")
            f.write(f"Average Accuracy: {avg_accuracy}\n")
            f.write(f"Average MCC: {avg_mcc}\n\n")
        
        all_n.append(n)
        all_accuracy.append(avg_accuracy)
        all_mcc.append(avg_mcc)
        
    return all_n, all_accuracy, all_mcc
        

if __name__ == "__main__":
    all_n, all_accruacy, all_mcc = evaluate_viterbi_algorithm()
    draw_graphs(all_n, all_accruacy, all_mcc)