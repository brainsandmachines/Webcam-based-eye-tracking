

# # 5/5 - the code is working
# # this is the code with information_gain for our subjects
# # using only the 50 images instead of all 1003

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
from pysaliency.models import ShuffledBaselineModel


# # Load the fixation_trains object from the file
with open('/home/hadarkatz/fixation_trains.pkl', 'rb') as f:
     my_fixations = pickle.load(f)

# #os.environ['PATH'] = f"C:\\Program Files\\MATLAB\\R2024a\\bin;{os.environ['PATH']}"
# os.environ['PATH'] = f'/usr/local/MATLAB/R2024a/bin/:{os.environ["PATH"]}'

def get_mit1003_corrected(*args, **kwargs):
    stimuli, fixations = pysaliency.get_mit1003(*args, **kwargs)
    stimuli.filenames = [filename.replace('\\', '/') for filename in stimuli.filenames]
    return stimuli, fixations

# Use the corrected function
mit_stimuli, mit_fixations = get_mit1003_corrected(location='pysaliency_datasets')

#Initialize potential bandwidths to test
bandwidths = np.linspace(0.1, 0.8, 40)

# # image_indices = [53,36,46,34,70,84,0,35,21,69,5,12,94,22,27,32,63,39,45,15,24,97,61,80,16,52,71,59,68,96,86,75,82,33,93,57,44,2,76,18,78,65,92,28,60,11,30,42,17,23]
image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]

image_indices= sorted(image_indices)
# # mit_stimuli_patrtial = mit_stimuli[image_indices]
# # mit_fixations_patrtial = mit_fixations.filter(np.where(np.isin(mit_fixations.n, image_indices))[0])

# # Initialize a DataFrame to store the results
# #results_df = pd.DataFrame(columns=['Image', 'TestSubject', 'Bandwidth', 'LogProb'])

results = []

# # Unique subjects
unique_subjects = np.unique(my_fixations.subjects)

reduced_stimuli, reduced_fixations = pysaliency.create_subset(mit_stimuli, mit_fixations, image_indices)

# Use the function and get both the filtered fixations and the inds mask
my_fixations = pysaliency.remove_out_of_stimulus_fixations(reduced_stimuli, my_fixations)

# #find the number of fixations per subject
fixations_per_subject = []
for test_subject_index in range(len(unique_subjects)):

     subject_fixations = my_fixations[my_fixations.subjects == test_subject_index]
     fixations_per_subject.append(len(subject_fixations.x))
     
# # test_subject_index = 0
# # for test_subject in unique_subjects:
for test_subject_index in range(len(unique_subjects)):
     test_subject = unique_subjects[test_subject_index] # this line in unnecessary becuase it equal to test_subject_index?
#    # Filter fixations to exclude the test subject
     train_indices = np.where(my_fixations.subjects != test_subject)[0]
     train_fixations = my_fixations.filter(train_indices) 

     for bandwidth in bandwidths:
         subject_test_indices = np.where(my_fixations.subjects == test_subject)[0]
         #test_fixations = my_fixations.filter_fixation_trains(subject_test_indices)
         test_fixations = my_fixations.filter(subject_test_indices)
    
         # Initialize KDE model with current bandwidth for training data
         # model = KDEGoldModel(mit_stimuli, train_fixations, bandwidth)
         parent_model = KDEGoldModel(reduced_stimuli, train_fixations, bandwidth)
         model = ShuffledBaselineModel(parent_model, reduced_stimuli, compute_size=(500, 500), library='numpy', prepopulate_cache=True)
         # Calculate the log likelihoods for these fixations
         ig = model.information_gains(reduced_stimuli, test_fixations)
        
         # Sum the log likelihoods to get the total log probability for the image
         information_gain = np.sum(ig)
        
         # Append results to the DataFrame
         results.append({
             # 'Image': i, 
             'TestSubject': test_subject,
             'Bandwidth': bandwidth, 
              #'LogProb': log_prob,
             'InformationGains': ig,
             'SumInformationGain': information_gain,
             'normalized SumInformationGain': information_gain / fixations_per_subject[test_subject_index],
             # 'Filename': filename
             #  Fixations: test_fixations.train_lengths[] 
         })

#     # test_subject_index += 1

results_df = pd.DataFrame(results)
saved_results = results_df.to_csv('/home/hadarkatz/IG_results_ourDATA_shuffle.csv', index=False)
print(results_df)
#max_IG_per_subject = results_df.groupby('subject')['SumInformationGain'].max()

