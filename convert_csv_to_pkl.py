import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import json
import pysaliency
import pickle
import requests
from io import BytesIO
from PIL import Image
from deprecated import deprecated
import json
import dill

with open('/home/hadarmenahem/pysaliency/randomNumbers.json', 'r') as f:
    randomNumbers = json.load(f)

# Sort the numbers
randomNumbers = sorted(randomNumbers)

# Load the CSV data for two subjects
csv_path0 = '/home/hadarmenahem/pysaliency/OPdata_proccesed.csv'
df0 = pd.read_csv(csv_path0)

csv_path1 = '/home/hadarmenahem/pysaliency/mydata (hadar)_proccesed.csv'
df1 = pd.read_csv(csv_path1)

# Load the CSV data for the new subject
csv_path2 = '/home/hadarmenahem/pysaliency/HMdata_proccesed.csv'  # replace with the actual path to HMdata.csv
df2 = pd.read_csv(csv_path2)

# Initialize lists to hold all fixation data for all subjects
all_train_xs = []
all_train_ys = []
all_train_ts = []
all_train_ns = []  # You will need to define how to get this
all_train_subjects = []  # New list to hold subject identifiers

image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]

# Function to process a dataframe
def process_df(df, subject_id):
    stringArray = []
    for i in range(50): 
        stringArray.append("https://res.cloudinary.com/dk2mwod5t/image/upload/" + str(randomNumbers[i]) + ".jpg")

    j=0
    # Loop through each image URL
    for image_url in stringArray:

        # Load the image from the URL
        image_data = requests.get(image_url).content
        image = Image.open(BytesIO(image_data))

        X, Y = image.size

        # Select data for the specific URL
        selected_rows = df[df['stimulus'] == image_url]

        # Loop through each row that matches the URL
        for i, (_, row) in enumerate(selected_rows.iterrows()):
            selected_data = row['webgazer_data']
            selected_target = row['webgazer_targets']

            # Convert the string representation of JSON to a list of dictionaries
            data_list = eval(selected_data)
            target_list = eval(selected_target)

            # Extract x and y values from the list
            x_values = [point['x'] for point in data_list]
            left = target_list['#jspsych-image-keyboard-response-stimulus']['left']
            left = np.ones_like(x_values) * left
            width = target_list['#jspsych-image-keyboard-response-stimulus']['width']
            width = np.ones_like(x_values) * width
            X_vec = np.ones_like(x_values) * X
            x_values = x_values * X_vec / width - X_vec * (left / width)

            y_values = [point['y'] for point in data_list]
            top = target_list['#jspsych-image-keyboard-response-stimulus']['top']
            top = np.ones_like(x_values) * top
            height = target_list['#jspsych-image-keyboard-response-stimulus']['height']
            height = np.ones_like(x_values) * height
            Y_vec = np.ones_like(x_values) * Y
            y_values = y_values * Y_vec / height - Y_vec * (top / height)

            t_values = [point['t'] for point in data_list]

            # Append the data to the lists
            all_train_xs.append(x_values)
            all_train_ys.append(y_values)
            all_train_ts.append(t_values)
            all_train_ns.append(j)
            all_train_subjects.append(subject_id)  # Append the subject id
        j+=1

# Process the dataframes
process_df(df0, 0)  # Process data for subject 1
process_df(df1, 1)  # Process data for subject 2
process_df(df2, 2)  # Process data for subject 3

# convert the lists into 2D numpy arrays where each list is padded to the length of the longest list
max_len = max(max(len(xs) for xs in all_train_xs), max(len(ys) for ys in all_train_ys), max(len(ts) for ts in all_train_ts))
train_xs_array = np.full((len(all_train_xs), max_len), np.nan)
train_ys_array = np.full((len(all_train_ys), max_len), np.nan)
train_ts_array = np.full((len(all_train_ts), max_len), np.nan)

# Fill the arrays
for i, (xs, ys, ts) in enumerate(zip(all_train_xs, all_train_ys, all_train_ts)):
    train_xs_array[i, :len(xs)] = xs
    train_ys_array[i, :len(ys)] = ys
    train_ts_array[i, :len(ts)] = ts

# Since there are two subjects, we create an array with the subject identifiers
train_subjects_array = np.array(all_train_subjects)

# Create a new DataFrame with the fixation data
fixation_trains = pysaliency.FixationTrains(
    train_xs = train_xs_array,
    train_ys = train_ys_array,
    train_ts = train_ts_array,
    train_ns = all_train_ns,
    train_subjects = train_subjects_array
)

# Save the fixation_trains object to a file
with open('/home/hadarmenahem/pysaliency/all_subjects_fixation_trains.pkl', 'wb') as f:
    dill.dump(fixation_trains, f)
