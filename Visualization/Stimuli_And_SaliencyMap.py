# in this code we create a saliency map for our data

import pickle
from pysaliency import FixationTrains
import pandas as pd
import pysaliency
from pysaliency.plotting import visualize_distribution
from pysaliency.baseline_utils import KDEGoldModel
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

# Load the fixation_trains object from the file
with open('fixation_trains_HM_no_saccade_disper(var)_interp_ver7.pkl', 'rb') as f:
    my_fixations = pickle.load(f)

# def get_mit1003_corrected(*args, **kwargs):
#    stimuli, fixations = pysaliency.get_mit1003(*args, **kwargs)
#    stimuli.filenames = [filename.replace('\\', '/') for filename in stimuli.filenames]
#    return stimuli, fixations

# #Use the corrected function
mit_stimuli, mit_fixations = pysaliency.get_mit1003(location='pysaliency_datasets')

# image_indices = [53,36,46,34,70,84,0,35,21,69,5,12,94,22,27,32,63,39,45,15,24,97,61,80,16,52,71,59,68,96,86,75,82,33,93,57,44,2,76,18,78,65,92,28,60,11,30,42,17,23]
image_indices = [205,39,200, 196, 52, 222, 0 ,197, 189, 216, 5, 34, 231, 35, 193, 38, 213, 41, 46, 183, 191, 234,50 ,55,184,204,217,210,20,233,224,53,57,195,230,208,45,2,218,186,54,214,229,194,211,180,15,43,185,190]
#image_indices=  sorted(image_indices)

# select the images and fixations corresponding to the 50 selected images
reduced_stimuli, reduced_fixations = pysaliency.create_subset(mit_stimuli, mit_fixations, image_indices)

my_fixations= pysaliency.remove_out_of_stimulus_fixations(reduced_stimuli, my_fixations)

# just our data
bandwidth = 0.11
# Initialize the model with the subject's fixations
model = KDEGoldModel(reduced_stimuli, reduced_fixations, bandwidth)

# Create a PDF file
with PdfPages('output_silencyMAP_HM_ver7_variance.pdf') as pdf:
    # For each stimulus
    for image_index in range(len(reduced_stimuli.stimuli)):
        # Create a subplot
        # Create a new figure for the subplots
        X =reduced_stimuli.shapes[image_index][0]
        Y = reduced_stimuli.shapes[image_index][1]
        #f, axs = plt.subplots(1, 2,figsize=(2*X/100, Y/100))
        f, axs = plt.subplots(1, 2)
            # Adjust the space between subplots
        
        # Display the image
        axs[0].imshow(reduced_stimuli.stimuli[image_index])
        # Display the fixations per image
        axs[0].scatter(my_fixations[my_fixations.n==image_index].x, my_fixations[my_fixations.n==image_index].y, 20, 'red', alpha=0.85)
        axs[0].set_axis_off()
        axs[0].set_title("Observed fixations")
    
        # Display the model log density
        #axs[1].matshow(model._log_density(reduced_stimuli[image_index]))
        #axs[1].set_axis_off()
        #axs[1].set_title(f"Model log density for image {image_index}")

        visualize_distribution(model.log_density(reduced_stimuli[image_index]))
        # add heat bar to the side of the plot
        axs[1].set_axis_off()
        axs[1].set_title("Mit1003 ground truth")
        plt.subplots_adjust(wspace=0.05, hspace=0.001)
        

        # Save the current figure to the PDF file
        pdf.savefig(f)
        plt.show()
        plt.close(f)
        
