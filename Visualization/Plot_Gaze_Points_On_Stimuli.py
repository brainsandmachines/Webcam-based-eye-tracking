

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import requests
from io import BytesIO
from PIL import Image
import json
from IPython import get_ipython
from IPython.display import display, Javascript
from base64 import b64encode, b64decode

import json
with open('C:/Users/hadar/Downloads/randomNumbers.json', 'r') as f:
    randomNumbers = json.load(f)

# Load the CSV data
csv_path = 'C:/Users/hadar/Downloads/yael_data.csv'
df = pd.read_csv(csv_path)
stringArray = [];

# Create a list of image URLs
for i in range(50): 
    stringArray.append("https://res.cloudinary.com/dk2mwod5t/image/upload/" + str(randomNumbers[i]) + ".jpg")
# Create a list of image URLs
for i in range(50): 
    stringArray.append("https://res.cloudinary.com/dk2mwod5t/image/upload/" + str(randomNumbers[i]) + ".jpg")

# Loop through each image URL
for image_url in stringArray:

    # Load the image from the URL
    image_data = requests.get(image_url).content
    image = Image.open(BytesIO(image_data))

    X, Y =image.size

    # Select data for the specific URL
    selected_data = df[df['stimulus'] == image_url]['webgazer_data'].iloc[0]
    selected_target=df[df['stimulus'] == image_url]['webgazer_targets'].iloc[0] 
    # Convert the string representation of JSON to a list of dictionaries
    data_list = eval(selected_data)
    target_list= eval(selected_target)
    # Extract x and y values from the list
    x_values = [point['x'] for point in data_list]
    left= target_list['#jspsych-image-keyboard-response-stimulus']['left']
    left= np.ones_like(x_values)*left
    width= target_list['#jspsych-image-keyboard-response-stimulus']['width']
    width= np.ones_like(x_values)*width
    X_vec= np.ones_like(x_values)*X
    x_values= x_values*X_vec/width- X_vec*(left/width)

    y_values = [point['y'] for point in data_list]
    top= target_list['#jspsych-image-keyboard-response-stimulus']['top']
    top= np.ones_like(x_values)*top
    height= target_list['#jspsych-image-keyboard-response-stimulus']['height']
    height= np.ones_like(x_values)*height
    Y_vec= np.ones_like(x_values)*Y
    y_values= y_values*Y_vec/height- Y_vec*(top/height)

    # Plot the data on the image
    plt.figure(figsize=(X/100, Y/100))  
    # new_im= image.resize((782,587))
    # plt.imshow(new_im)
    plt.imshow(image)

    # # Plot x and y values on the image
    plt.scatter(x_values, y_values, color='red', marker='o', label='WebGazer Data')

    # Show the plot
    plt.title(f'WebGazer Data for {image_url}')
    plt.legend()
    plt.show()
