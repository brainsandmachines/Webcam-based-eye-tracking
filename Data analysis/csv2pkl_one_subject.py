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

# Load the CSV data
csv_path = '/home/hadarmenahem/pysaliency/SA2_data half.csv'
df = pd.read_csv(csv_path)
stringArray = [];

# Initialize lists to hold all fixation data for all trains (subjects)
all_train_xs = []
all_train_ys = []
all_train_ts = []
all_train_ns = []  # You will need to define how to get this

# image_indices = [53,36,46,34,70,84,0,35,21,69,5,12,94,22,27,32,63,39,45,15,24,97,61,80,16,52,71,59,68,96,86,75,82,33,93,57,44,2,76,18,78,65,92,28,60,11,30,42,17,23]
image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]


# Create a list of image URLs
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
    j+=1
        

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

# Since there's only one subject, we can just create an array of ones for the subjects
#train_subjects_array = np.ones(len(all_train_xs))
train_subjects_array = np.zeros(len(all_train_xs))

# Create a new DataFrame with the fixation data
fixation_trains = pysaliency.FixationTrains(
    train_xs = train_xs_array,
    train_ys = train_ys_array,
    train_ts = train_ts_array,
    train_ns = all_train_ns,
    train_subjects = train_subjects_array
)

# Save the fixation_trains object to a file
#with open('/home/hadarkatz/fixation_trains_HK.pkl', 'wb') as f:
#    pickle.dump(fixation_trains, f)    # Add an indented block of code here if needed
with open('/home/hadarmenahem/pysaliency/fixation_trains_SA2_W_saccade.pkl', 'wb') as f:
    dill.dump(fixation_trains, f)    # Add an indented block of code here if needed














# # 29/6 pkl removing saccades, interpolation and filtering 
# import numpy as np
# import pysaliency
# import pickle
# from cateyes import classify_dispersion
# import matplotlib.pyplot as plt
# from matplotlib.backends.backend_pdf import PdfPages
# import dill
# from scipy.interpolate import interp1d
# from cateyes.classification import _get_time
# from pysaliency import FixationTrains
# from scipy.ndimage import median_filter
# import dill as pickle 
# from scipy.ndimage import median_filter

# # Load the fixation_trains object from the file
# with open('/home/hadarmenahem/pysaliency/fixation_trains_HM_22jun_W_saccade.pkl', 'rb') as f:
#     my_fixations = pickle.load(f)

# def resample_to_fixed_rate(times, data, fixed_rate):
#     """Resample data to a fixed rate using interpolation."""
#     new_times = np.arange(times[0], times[-1], 1.0 / fixed_rate)
#     interp_func = interp1d(times, data, kind='linear', fill_value='extrapolate')
#     data_interp = interp_func(new_times)
#     return new_times, data_interp

# mit_stimuli, mit_fixations = pysaliency.get_mit1003(location='pysaliency_datasets')


# image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]

# image_indices = sorted(image_indices)


# reduced_stimuli, reduced_fixations = pysaliency.create_subset(mit_stimuli, mit_fixations, image_indices)


# sfreq = 34
# window_length = 150
# threshold = 14
# i=0
# arr=[]
# all_x = []
# all_y = []
# all_times = []
# results = []
# img_ind= np.unique(my_fixations.n)

# #Classification:
# for i in img_ind:
#     x = my_fixations.x[my_fixations.n == i]
#     y = my_fixations.y[my_fixations.n == i]
#     time = my_fixations.t[my_fixations.n == i]
    
#     # infer number of samples from windowlen
#     n_samples = int(sfreq * window_length/1000)
#     filtered_x = median_filter(x, size=n_samples)  # size can be adjusted
#     filtered_y = median_filter(y, size=n_samples)  # size can be adjusted

#     # Process time argument
#     times, _ = _get_time(filtered_x, time / 1000, warn_sfreq=True)
    
#     # Resample to a fixed rate
#     new_times, x = resample_to_fixed_rate(times, filtered_x, sfreq)
#     _, y = resample_to_fixed_rate(times, filtered_y, sfreq)

#     all_x.append(x)
#     all_y.append(y)
#     all_times.append(new_times)

# # Find the maximum length of all fixation trains
# max_length = max(len(x) for x in all_x)

# # Pad the sequences with np.nan to ensure all trains have the same length
# def pad_sequence(seq, max_length):
#     padded = np.full(max_length, np.nan)
#     padded[:len(seq)] = seq
#     return padded

# train_xs = np.array([pad_sequence(x, max_length) for x in all_x])
# train_ys = np.array([pad_sequence(y, max_length) for y in all_y])
# train_ts = np.array([pad_sequence(times, max_length) for times in all_times])
# train_ns = np.arange(len(all_x))  # Assuming each train gets a unique index
# train_subjects = np.full(len(all_x), 1)  # Assuming subject ID 1 for simplicity

# # creating a new FixationTrains object with the interpolated data
# new_fixations = FixationTrains(train_xs, train_ys, train_ts, train_ns, train_subjects)

# #Classification:
# for i in img_ind:
#         x= new_fixations.x[new_fixations.n==i]
#         y = new_fixations.y[new_fixations.n==i]
#         time = new_fixations.t[new_fixations.n==i]

#         # process time argument
#         times, sfreq = _get_time(x, time, warn_sfreq=True)

#         # if n_samples smaller than 1 break the loop 
#         if n_samples < 1:
#             print('n_samples smaller than 1 for window_length: ', window_length, ' and threshold: ', threshold)
#             break_flag = True
#             # make an array of 'Saccade' for classes
#             classes = np.array(['Saccade']*len(x))
#         else:
#             segments , classes = classify_dispersion(x, y, time, threshold, window_length/1000, return_discrete=False)
#             arr = np.concatenate((arr, classes))

# only_fixations = new_fixations.filter(np.where(arr=='Fixation')[0])
# with open('/home/hadarmenahem/pysaliency/fixation_trains_HM_ver7_filt_interp_NO_sacc2.pkl', 'wb') as f:
#      pickle.dump(new_fixations, f)
