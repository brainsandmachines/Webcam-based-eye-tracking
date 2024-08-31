# plotting IG vs threshold and window length using leave-one-out
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set the working directory to the correct path
os.chdir('C:/Users/hadar/OneDrive/second year/Project/nisui/pysaliency/NEWfinal')

# List of CSV files to process
csv_files = [
    'IG_with_th_wl_interp_results_HM_ver7_VAR_NEWfinal3.csv',
    'IG_with_th_wl_interp_results_SI_ver7_VAR_NEWfinal3.csv', 
    'IG_with_th_wl_interp_results_RB_ver7_VAR_NEWfinal3.csv',
    'IG_with_th_wl_interp_results_IL_ver7_VAR_NEWfinal3.csv',
    'IG_with_th_wl_interp_results_YS2_ver7_VAR_NEWfinal3.csv',
    'IG_with_th_wl_interp_results_OAO_ver7_VAR_NEWfinal3.csv',
    'IG_with_th_wl_interp_results_OP_ver7_VAR_NEWfinal3.csv'
]


# Loop over the CSV files to create leave-one-out heatmaps
for i, leave_out_csv in enumerate(csv_files):
    # Initialize an empty list to store pivot tables for other participants
    pivot_tables = []
    
    # Loop over the CSV files again, excluding the current participant (leave-one-out)
    for j, csv_file in enumerate(csv_files):
        if i != j:  # Exclude the current participant
            results_df = pd.read_csv(csv_file)
            pivot_table = results_df.pivot_table(index='window_length', columns='threshold', values='normalized SumInformationGain')
            
            # Change all the values of the threshold and window_length to be integers
            pivot_table.index = pivot_table.index.astype(int)
            pivot_table.columns = pivot_table.columns.astype(int)
            
            # Append the pivot table to the list
            pivot_tables.append(pivot_table)
    
    # Calculate the average pivot table for the other participants
    average_pivot_table = sum(pivot_tables) / len(pivot_tables)
    
    # Plot the heatmap of the average pivot table for the current participant
    plt.figure(figsize=(10, 8))
    ax = sns.heatmap(average_pivot_table, cmap='viridis', annot=True, fmt='.2f', linewidths=.5)
    cbar = ax.collections[0].colorbar
    cbar.ax.set_title('IG', loc='left')
    plt.title(f'Leave-One-Out: Average Information Gain', fontsize=14)
    plt.xlabel('Threshold')
    plt.ylabel('Window Length')
    
    # Save the heatmap for each participant
    # plt.savefig(f'heatmap_excluding_{os.path.basename(leave_out_csv).split("_")[3]}.png')
    plt.show()
