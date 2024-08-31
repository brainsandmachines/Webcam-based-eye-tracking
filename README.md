Webcam-Based Eye Tracking: Analysis and Code
==========

**Overview:**

This repository contains the code, data, and documentation for the project titled "Extending Free-Viewing Research Beyond the Laboratory: Evaluating Web-Based Eye Tracking Versus Laboratory Conditions." This study aims to assess the feasibility of using webcam-based eye tracking for remote experiments by comparing the results with a well-established laboratory-based eye-tracking dataset, MIT1003, which is available at [https://people.csail.mit.edu/tjudd/WherePeopleLook/index.html].

**1. JS experiment**
The experiment is written in JavaScript using the JsPsych library with the WebGazer extension. The experiment includes a 'chin rest' plugin to assess the visual angle of the participant, as well as calibration and validation steps. After these steps, the experiment begins, and participants view 50 images from the MIT1003 dataset twice (for a total of 100 images), with a short calibration step between images.

To select the 50 images used in the experiment, we generated 50 random numbers, which correspond to the image indices in the MIT1003 dataset. These numbers are stored in the randomNumbers.json file located in the data folder.

To save the data locally, type the following command in the developer console:
```
  jsPsych.data.get().localSave('csv','mydata.csv');
```
*Note: We used some custom plug-ins that are available in the experiment folder, including the chin-rest, calibration, validation, and WebGazer extension.*

**2. Data Analysis**
* pysaliency: For data analysis, we used the Pysaliency library, which can be found at [https://github.com/matthias-k/pysaliency?tab=readme-ov-file#using-octave]
Pysaliency uses specific data types for fixations. To apply Pysaliency functions to the data collected from the experiment, we used the script **csv2pkl_one_subject.py**

* classification: We used the I-DT algorithm for classification with some adjustments. The updated algorithm is available in the analysis folder.
  
**3. Visualization**
The Visualizations folder contains various graphs and plots generated during the analysis



