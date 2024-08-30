# finding the optimal BW by finding the maxmimum bandwidth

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


# Load the fixation_trains object from the file
with open('fixation_trains_SA2_no_saccade_disper(var)_interp_ver7.pkl', 'rb') as f:
    my_fixations = pickle.load(f)


#os.environ['PATH'] = f"C:\\Program Files\\MATLAB\\R2024a\\bin;{os.environ['PATH']}"
# os.environ['PATH'] = f'/usr/local/MATLAB/R2024a/bin/:{os.environ["PATH"]}'
mit_stimuli, mit_fixations = pysaliency.get_mit1003(location='pysaliency_datasets')

# # Initialize potential bandwidths to test
bandwidths = np.linspace(0.1, 0.3, 10)

# # image_indices = [53,36,46,34,70,84,0,35,21,69,5,12,94,22,27,32,63,39,45,15,24,97,61,80,16,52,71,59,68,96,86,75,82,33,93,57,44,2,76,18,78,65,92,28,60,11,30,42,17,23]
image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]

# image_indices = sorted(image_indices)
# # mit_stimuli_patrtial = mit_stimuli[image_indices]

results = []

reduced_stimuli, reduced_fixations = pysaliency.create_subset(mit_stimuli, mit_fixations, image_indices)

my_fixations= pysaliency.remove_out_of_stimulus_fixations(reduced_stimuli, my_fixations)


for bandwidth in bandwidths:
    
     model = KDEGoldModel(reduced_stimuli, reduced_fixations, bandwidth)
    
     # Calculate the information gain for these fixations
     ig = model.information_gains(reduced_stimuli, my_fixations)
    
     # Sum the information gain 
     information_gain = np.sum(ig)
    
    # Append results to the DataFrame
     results.append({
        # 'Image': i, 
        #'TestSubject': test_subject,
        'Bandwidth': bandwidth, 
        'InformationGains': ig,
        'SumInformationGain': information_gain,
        'normalized SumInformationGain': information_gain / len(my_fixations.x),

    })

#     # test_subject_index += 1

results_df = pd.DataFrame(results)
saved_results = results_df.to_csv('/home/hadarmenahem/pysaliency/IG_results_SA2_ver7_intrp.csv', index=False)
print(results_df)
#max_IG_per_subject = results_df.groupby('subject')['SumInformationGain'].max()
