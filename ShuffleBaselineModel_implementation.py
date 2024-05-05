# # code for ShuffledBaselineModel logprob2 to get an example for "bad" results
# # saturday 4/5/24

import numpy as np
import os
from typing import Union

# #import matplotlib.pyplot as plt
import pandas as pd
import pysaliency
from sklearn.model_selection import LeaveOneOut
from scipy.stats import gaussian_kde
from pysaliency.baseline_utils import KDEGoldModel
from pysaliency import Fixations
from pysaliency.models import ShuffledBaselineModel

##os.environ['PATH'] = f"C:\\Program Files\\MATLAB\\R2024a\\bin;{os.environ['PATH']}"
##os.environ['PATH'] = f'/usr/local/MATLAB/R2024a/bin/:{os.environ["PATH"]}'
mit_stimuli, mit_fixations = pysaliency.get_mit1003(location='C:/projectX/datasets')

df = pd.read_csv('max_log2_and_bandwidth_per_subjectMIT1003.csv')
bandwidths = df['Bandwidth'].tolist()

# # image_indices = [53,36,46,34,70,84,0,35,21,69,5,12,94,22,27,32,63,39,45,15,24,97,61,80,16,52,71,59,68,96,86,75,82,33,93,57,44,2,76,18,78,65,92,28,60,11,30,42,17,23]
image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]

image_indices=  sorted(image_indices)
# # mit_stimuli_patrtial = mit_stimuli[image_indices]
# # mit_fixations_patrtial = mit_fixations.filter(np.where(np.isin(mit_fixations.n, image_indices))[0])

# # Initialize a DataFrame to store the results
# #results_df = pd.DataFrame(columns=['Image', 'TestSubject', 'Bandwidth', 'LogProb'])

results = []

# # Unique subjects
unique_subjects = np.unique(mit_fixations.subjects)
reduced_stimuli, reduced_fixations = pysaliency.create_subset(mit_stimuli, mit_fixations, image_indices)

# #find the number of fixations per subject
fixations_per_subject = []
for test_subject_index in range(len(unique_subjects)):

     subject_fixations = reduced_fixations[reduced_fixations.subjects == test_subject_index]
     fixations_per_subject.append(len(subject_fixations.x))


# # test_subject_index = 0
# for test_subject in unique_subjects:
for test_subject_index in range(len(unique_subjects)):
     test_subject = unique_subjects[test_subject_index] # this line in unnecessary becuase it equal to test_subject_index?
     # Filter fixations to exclude the test subject
     train_indices = np.where(reduced_fixations.subjects != test_subject)[0]
     train_fixations = reduced_fixations.filter(train_indices) 


 # Initialize KDE model with current bandwidth for training data
     #parent_model = KDEGoldModel(mit_stimuli, train_fixations, bandwidths[test_subject_index])
     parent_model = KDEGoldModel(reduced_stimuli, train_fixations, bandwidths[test_subject_index])
     model = ShuffledBaselineModel(parent_model, reduced_stimuli, compute_size=(500, 500), library='numpy', prepopulate_cache=True)

     subject_test_indices = np.where(reduced_fixations.train_subjects == test_subject)[0]
     test_fixations = reduced_fixations.filter_fixation_trains(subject_test_indices)


     # Calculate the log likelihoods for these fixations
     # The method uses the _log_density method of the ShuffledBaselineModel to calculate the likelihoods, and then takes the logarithm of these likelihoods
     log_likelihoods = model.log_likelihoods(reduced_stimuli, test_fixations)

     #convert log_likelihoods to be in log2 becuease the log_likelihoods are in exp base
     log2_likelihoods = log_likelihoods/np.log(2)
    
     # Sum the log likelihoods to get the total log probability for the image
     log2_prob = np.sum(log2_likelihoods)
    
     # Append results to the DataFrame
     results.append({
         # 'Image': i, 
         'log_likelihoods': log_likelihoods,
         'TestSubject': test_subject,
         'Bandwidth': bandwidths[test_subject_index], 
         'LogProb': log2_prob,
         'Log2_likelihoods': log2_likelihoods,
         'normalized Log2Prob': log2_prob / fixations_per_subject[test_subject_index],
         # 'InformationGain': ig,
         # 'Filename': filename
         #  Fixations: test_fixations.train_lengths[] 
     })

#     # test_subject_index += 1

results_df = pd.DataFrame(results)
saved_results = results_df.to_csv('results_ShuffleBaselineModel_log2_MIT1003.csv', index=False)
#print(results_df)
#max_logprob_per_subject = results_df.groupby('TestSubject')['LogProb'].max()
