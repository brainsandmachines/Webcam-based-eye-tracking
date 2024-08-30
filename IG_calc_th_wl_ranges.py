# calculating IG for every image, if there's no fixations the IG is 0
# using classify_dispersion to remove saccades
# using only the 50 images instead of all 1003

import numpy as np
import os
from typing import Union

# import matplotlib.pyplot as plt
import pandas as pd
import pysaliency
from sklearn.model_selection import LeaveOneOut
from scipy.stats import gaussian_kde
from pysaliency.baseline_utils import KDEGoldModel
from pysaliency import Fixations
import pickle
from cateyes import classify_velocity
from cateyes import classify_dispersion
import dill
from cateyes.classification import _get_time
from scipy.interpolate import interp1d
import math
from pysaliency import FixationTrains

# Load the fixation_trains object from the file
with open('fixation_trains_OP_W_saccade.pkl', 'rb') as f:
    my_fixations = pickle.load(f)


#os.environ['PATH'] = f"C:\\Program Files\\MATLAB\\R2024a\\bin;{os.environ['PATH']}"
# os.environ['PATH'] = f'/usr/local/MATLAB/R2024a/bin/:{os.environ["PATH"]}'
mit_stimuli, mit_fixations = pysaliency.get_mit1003(location='pysaliency_datasets')

# # Initialize potential bandwidths to test
bandwidth = 0.2

# # image_indices = [53,36,46,34,70,84,0,35,21,69,5,12,94,22,27,32,63,39,45,15,24,97,61,80,16,52,71,59,68,96,86,75,82,33,93,57,44,2,76,18,78,65,92,28,60,11,30,42,17,23]
image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]

# image_indices = sorted(image_indices)
# # mit_stimuli_patrtial = mit_stimuli[image_indices]

results = []

reduced_stimuli, reduced_fixations = pysaliency.create_subset(mit_stimuli, mit_fixations, image_indices)

window_lengths = np.linspace(90,210,5)
thresholds = np.arange(165, 216, 10)
break_flag = False

def resample_to_fixed_rate(times, data, fixed_rate):
    """Resample data to a fixed rate using interpolation."""
    new_times = np.arange(times[0], times[-1], 1.0 / fixed_rate)
    interp_func = interp1d(times, data, kind='linear', fill_value='extrapolate')
    data_interp = interp_func(new_times)
    return new_times, data_interp


sfreq = 34
# Interpolate the data before looping over window lengths and thresholds
all_x = []
all_y = []
all_times = []
img_ind = np.unique(my_fixations.n)

for i in img_ind:
    x = my_fixations.x[my_fixations.n == i]
    y = my_fixations.y[my_fixations.n == i]
    time = my_fixations.t[my_fixations.n == i]

    # Process time argument
    times, _ = _get_time(x, time / 1000, warn_sfreq=True)

    # Resample to a fixed rate
    new_times, x = resample_to_fixed_rate(times, x, sfreq)
    _, y = resample_to_fixed_rate(times, y, sfreq)

    all_x.append(x)
    all_y.append(y)
    all_times.append(new_times)

# Find the maximum length of all fixation trains
max_length = max(len(x) for x in all_x)

# Pad the sequences with np.nan to ensure all trains have the same length
def pad_sequence(seq, max_length):
    padded = np.full(max_length, np.nan)
    padded[:len(seq)] = seq
    return padded

train_xs = np.array([pad_sequence(x, max_length) for x in all_x])
train_ys = np.array([pad_sequence(y, max_length) for y in all_y])
train_ts = np.array([pad_sequence(times, max_length) for times in all_times])
train_ns = np.arange(len(all_x))  # Assuming each train gets a unique index
train_subjects = np.full(len(all_x), 1)  # Assuming subject ID 1 for simplicity

new_fixations = FixationTrains(train_xs, train_ys, train_ts, train_ns, train_subjects)

# with open('new_fixation_trains_interp.pkl', 'wb') as f:
#     pickle.dump(new_fixations, f)


for window_length in window_lengths:
    for threshold in thresholds:
        # classifying the fixations and saccades using classify_velocity function
        # loop over the 50 images
        i=0
        arr=[]
        for i in img_ind:
            x= new_fixations.x[new_fixations.n==i]
            y = new_fixations.y[new_fixations.n==i]
            time = new_fixations.t[new_fixations.n==i]

            # process time argument
            times, sfreq = _get_time(x, time, warn_sfreq=True)

            # infer number of samples from windowlen
            n_samples = int(sfreq * window_length/1000)

            # if n_samples smaller than 1 break the loop 
            if n_samples < 1:
                print('n_samples smaller than 1 for window_length: ', window_length, ' and threshold: ', threshold)
                break_flag = True
                # make an array of 'Saccade' for classes
                classes = np.array(['Saccade']*len(x))
                break
            else: segments , classes = classify_dispersion(x, y, time, threshold, window_length/1000, return_discrete=False)

            # segments , classes = classify_dispersion(x, y, time/1000, threshold, window_length/1000, return_discrete=False)
            # concatenate the classes an array
            arr = np.concatenate((arr, classes))


        # take from my_fixations only the fixations and remove the saccades
        only_fixations = new_fixations.filter(np.where(arr=='Fixation')[0])
        # with open('/home/hadarmenahem/pysaliency/fixation_trains_HM_ver5.pkl', 'wb') as f:
        #     dill.dump(my_fixations, f)

        only_fixations= pysaliency.remove_out_of_stimulus_fixations(reduced_stimuli, only_fixations)
        
        model = KDEGoldModel(reduced_stimuli, reduced_fixations, bandwidth)

        all_ig=[]

        # loop over images
        for i in img_ind:
            
            # check if there are any fixation for the image
            if len(only_fixations.x[only_fixations.n==i]) == 0:
                ig_per_im = 0
            else:
                # Calculate the information gain for these fixations in the relevant image
                ig = model.information_gains(reduced_stimuli, only_fixations[only_fixations.n==i])
                ig_per_im = np.sum(ig)/len(ig)
            
            # append the IG per image to the list
            all_ig.append(ig_per_im)



        # Sum the information gain 
        information_gain = np.sum(all_ig)/len(all_ig)
    
        
        # Append results to the DataFrame
        results.append({
            'Bandwidth': bandwidth, 
            'normalized SumInformationGain': information_gain ,
            'threshold': threshold,
            'window_length': window_length
        })



results_df = pd.DataFrame(results)
saved_results = results_df.to_csv('/home/hadarmenahem/pysaliency/IG_with_th_wl_interp_results_OP_ver7_VAR_NEWfinal3.csv', index=False)
print(results_df)
#max_IG_per_subject = results_df.groupby('subject')['SumInformationGain'].max()
