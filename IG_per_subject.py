# plotting the IG for MIT1003 subjects and our experiment subjects in bars
import numpy as np
import matplotlib.pyplot as plt

# Participants
participants_mit1003 = np.arange(1, 16)  # Participants for MIT1003
participants_webgazer = np.arange(16, 23)  # Participants for WebGazer

# Data
mit1003_ig_full = [2.34, 1.72, 1.95, 2.96, 2.38, 2.79, 2.11, 1.47, 1.25, 2.15, 2.29, 2.09, 2.21, 2.05, 2.37]
webgazer_IG2 = [1.51, 1.28, 1.05, 1.09, 1.52, 0.952, 1.37]
webgazer_IG3 = [1.07, 1.09, 1.15, 1.12, 1.08, 1.12, 1.12]

# Plot the figure
fig, ax = plt.subplots(figsize=(8, 5))

bar_width = 0.4  # Reduced bar width for better visibility

# Plot MIT1003 participants
bars_mit1003 = ax.bar(participants_mit1003, mit1003_ig_full, color='blue', alpha=0.3, width=0.5, label='MIT1003 Subjects')

# Plot WebGazer participants with side-by-side bars
bars_webgazer_raw = ax.bar(participants_webgazer - bar_width/2, webgazer_IG2, color='salmon', alpha=0.5, width=bar_width, label='WebGazer Subjects')
bars_webgazer_classified = ax.bar(participants_webgazer + bar_width/2, webgazer_IG3, color='gold', alpha=0.5, width=bar_width, label='WebGazer Subjects - Refined')

# Set labels and title
ax.set_xlabel('Participant')
ax.set_ylabel('Normalized IG')
ax.set_title('Information Gain by Test Subject')

# Add uniform baseline line
ax.axhline(y=0, color='red', linestyle='-', label='Uniform Baseline: 0.00')

# Add legend
ax.legend()

# Display the plot
plt.tight_layout()
plt.show()
