Webcam-Based Eye Tracking: Analysis and Code
==========

**Overview:**

This repository contains the code, data, and documentation for the project titled "Extending Free-Viewing Research Beyond the Laboratory: Evaluating Web-Based Eye Tracking Versus Laboratory Conditions." This study aims to assess the feasibility of using webcam-based eye tracking for remote experiments by comparing the results with a well-established laboratory-based eye-tracking dataset- MIT1003 which is avaliable at [https://people.csail.mit.edu/tjudd/WherePeopleLook/index.html].

**1. JS experiment**
The experiment is written in JavaScrip using JsPsych libarary with the WebGazer extantion. the experiment encludes 'chin rest' plugin to asses the visual angle of the participant, a calibration step and validation. after these steps the experiment begins, participent view 50 images from MIT1003 twice (overall 100 images) with a short calibration step between images.
to save the data loaclly type in the developer console:
```
  jsPsych.data.get().localSave('csv','mydata.csv');
```
* notice that we used some of our costum plug-ins that are avaliable in the experiment folder. (chin-rest, calibration, validation, and webgazer extention).

**2. Data Analysis**
* pysaliency: in our data analysis we used pysaliency library [https://github.com/matthias-k/pysaliency?tab=readme-ov-file#using-octave]
Pysaliency uses certain types for the fixations. in order to use pysaliecy function on the data colleceted from the experiment we used **csv2pkl_one_subject.py**

* classification: we used the I-DT algorithm for classification with some adjusments- the updated algoritm is in the folder

**3. Visualizations**



**Dependencies:**
you need to install these packages:
-pysaliency
