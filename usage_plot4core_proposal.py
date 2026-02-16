"""
plot usage data for different instruments
(line plot + bar plot)
"""


import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

# input data:
dir_in = r'D:\GoogleDrive\Proposals\CORE2026\plt'


#%%---- hand held spectrometer---------------------
df_in = pd.read_excel(f'{dir_in}/Usage&UserData.xlsx', sheet_name='handheld spectroscopy')
# only keep necessary columns
df_in = df_in.loc[:, ['year', 'dry/fresh', 'samples processed']]

# summarize dry and fresh count per year
df_c = df_in.groupby(['year', 'dry/fresh'])['samples processed'].sum().reset_index()
df = df_c.pivot(index='year', columns='dry/fresh', values='samples processed').reset_index()
df.columns = ['year', 'Laboratory (Dry/Milled Spectra)', 'Field (Fresh/Green Leaf Spectra)']


df['Annual Total'] = df[['Laboratory (Dry/Milled Spectra)', 'Field (Fresh/Green Leaf Spectra)']].sum(axis=1)
df['Cumulative Volume'] = df['Annual Total'].cumsum()


# 1. Setup New Yorker Style Elements
# Using serif fonts and a muted, sophisticated palette
plt.rcParams['font.family'] = 'serif'
plt.rcParams['axes.linewidth'] = 1.2
ny_colors = ['#5D6D7E', '#AAB7B8', '#D5DBDB']  # Muted blues/grays
cumulative_color = '#17202A'  # Deep charcoal ink

# 2. Plotting

fig, ax1 = plt.subplots(figsize=(7, 4.9), facecolor='#FDFCF0')  # Off-white paper background
ax1.set_facecolor('#FDFCF0')

# Stacked bar plot
df.plot(kind='bar', x='year', y=['Laboratory (Dry/Milled Spectra)', 'Field (Fresh/Green Leaf Spectra)'],
        stacked=True, ax=ax1, color=ny_colors, width=0.6, edgecolor='black', linewidth=1)

# Stylizing Axes
ax1.set_ylabel('Annual Spectral Samples', fontsize=12, labelpad=15, fontstyle='italic')
# ax1.set_xlabel('The Passing Years', fontsize=12, labelpad=10)
ax1.set_xlabel('')

# 3. Secondary axis for cumulative line
ax2 = ax1.twinx()
ax2.plot(range(len(df['year'])), df['Cumulative Volume'],
         color=cumulative_color, marker='o', markersize=4, linewidth=2, label='Total Accumulation')

ax2.set_ylabel('Cumulative Spectral Samples', color=cumulative_color, fontsize=12, labelpad=15, fontstyle='italic')

# Cleaning up the spines (border)
for ax in [ax1, ax2]:
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
# ax1.set_ylim(0, 35000)
# ax2.set_ylim(0, 120000)
ax1.grid(axis='y', linestyle='--', alpha=0.3)

# add legend
legend_elements = ax1.get_legend_handles_labels()[0]
legend_elements.append(Line2D([0], [0], color='#222222', marker='o', label='Cumulative Total'))
ax1.legend(handles=legend_elements, loc='upper left', frameon=False,
           bbox_to_anchor=(0, 1.1), ncol=2, fontsize=9)
# Custom Title - Editorial style
plt.title('Handheld Spectrometer Usage',
          fontsize=15, pad=40, fontweight='bold', loc='left')
plt.tight_layout()
# plt.show()
plt.savefig(f'{dir_in}/handheld_usage2.png', dpi=300)
plt.close()

#%%--------------------HySpex break down -------------------------------------------

df_in = pd.read_csv(f'{dir_in}/hyspex_breakdown_by_category.csv')
# re-organize the df for plotting
df_in['Region'] = df_in['client_category'].str.split('-').str.get(0)
df_in['Category'] = df_in['client_category'].str.split('-').str.get(1)
df = df_in.loc[:, ['year', 'Region', 'Category', 'raw_data_volume']]


# Pre-process: Ensure values are summed if there are multiple entries for the same Year/Region/Cat
df = df.groupby(['year', 'Region', 'Category'])['raw_data_volume'].sum().reset_index()

# 2. Setup Dimensions and Colors
years = sorted(df['year'].unique())
regions = sorted(df['Region'].unique())
# all_categories = df['Category'].unique()
all_categories = [' FUNDED RESEARCH', ' OPERATIONS', ' UNIVERSITY', ' GOVERNMENT', ' INDUSTRY', ' TRIBES']
# Map colors to unique categories
colors = [
    '#5B7C8D', '#8BA8B7', # The Blues
    '#6B3429', '#AD6251', '#D99B7D', '#F6E2D8' # new Clays
    # '#A35D4D', '#C27664', '#D68966', '#E4A68B' # The Clays
]
color_map = {cat: colors[i % len(colors)] for i, cat in enumerate(all_categories)}

# 3. Create the Plot
plt.rcParams['font.family'] = 'serif'
fig, ax1 = plt.subplots(figsize=(8.4, 4.9), facecolor='#fdfcf0') # (12, 7)
ax1.set_facecolor('#fdfcf0')

bar_width = 0.35
x_indexes = np.arange(len(years))

# Loop through each region to build the side-by-side groups
for i, region in enumerate(regions):
    offset = (i - 0.5) * (bar_width + 0.05)
    region_df = df[df['Region'] == region]

    # Track the "bottom" for stacking
    bottoms = np.zeros(len(years))

    # Identify categories specific to this region
    region_categories = region_df['Category'].unique()

    for cat in region_categories:
        # Get values for this category across all years (filling missing years with 0)
        cat_df = region_df[region_df['Category'] == cat]
        values = [cat_df[cat_df['year'] == y]['raw_data_volume'].sum() for y in years]

        ax1.bar(x_indexes + offset, values, bar_width, bottom=bottoms,
                label=cat, color=color_map[cat], edgecolor='#333333',
                linewidth=0.7, alpha=1.0 if i == 0 else 0.7)
        bottoms += values

# 4. Global Cumulative Line
# Sum all usage by year for the trend line
global_annual = df.groupby('year')['raw_data_volume'].sum()
cumulative_vals = global_annual.cumsum()

ax2 = ax1.twinx()
ax2.plot(x_indexes, cumulative_vals, color='#222222', marker='o', linewidth=2)

# 5. Styling
ax1.set_xticks(x_indexes)
ax1.set_xticklabels(years)
ax1.set_ylabel('Annual Data Volume (TB)', fontstyle='italic')
ax2.set_ylabel('Cumulative Data Volume (TB)', labelpad=20, fontstyle='italic')

# Professional Finish
for ax in [ax1, ax2]:
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.tick_params(axis='both', length=0)
ax1.grid(axis='y', linestyle=':', alpha=0.4)

# Dynamic Legend
legend_elements = [Patch(facecolor=color_map[cat], label=cat) for cat in all_categories]
legend_elements.append(Line2D([0], [0], color='#222222', marker='o', label='Cumulative Total'))
ax1.legend(handles=legend_elements, loc='upper left', frameon=False,
           bbox_to_anchor=(0, 1.2), ncol=4, fontsize=9) # if using figsize(12, 7), do (0, 1.15)

plt.title('HySpex Data Volume By Client Category ',
          pad=60, fontsize=15, fontweight='bold', loc='left')

plt.tight_layout()
# plt.show()
plt.savefig(f'{dir_in}/hyspex_breakdown_by_category2.png', dpi=300)

#%%--------------------HySpex break down by context --------------------------------
df_in = pd.read_csv(f'{dir_in}/hyspex_breakdown_by_context.csv')
# only keep necessary columns
df_in = df_in.loc[:, ['year', 'ecological_context', 'raw_data_volume']]

# summarize dry and fresh count per year
df_c = df_in.groupby(['year', 'ecological_context'])['raw_data_volume'].sum().reset_index()
df = df_c.pivot(index='year', columns='ecological_context', values='raw_data_volume').reset_index()

df['Annual Total'] = df[['AGRICULTURE', 'AQUATIC', 'NATURAL VEGETATION',
       'OTHER/MANAGED']].sum(axis=1)
df['Cumulative Volume'] = df['Annual Total'].cumsum()


# 1. Setup New Yorker Style Elements
# Using serif fonts and a muted, sophisticated palette
plt.rcParams['font.family'] = 'serif'
plt.rcParams['axes.linewidth'] = 1.2
ny_colors = ['#5b7c8d', '#8ba8b7', '#cadbe3', '#94a3a3', '#5a5a5a']  # Muted blues/grays
cumulative_color = '#17202A'  # Deep charcoal ink

# 2. Plotting

fig, ax1 = plt.subplots(figsize=(7, 4.9), facecolor='#FDFCF0')  # Off-white paper background
ax1.set_facecolor('#FDFCF0')

# Stacked bar plot
df.plot(kind='bar', x='year', y=['AGRICULTURE', 'AQUATIC', 'NATURAL VEGETATION',
       'OTHER/MANAGED'],
        stacked=True, ax=ax1, color=ny_colors, width=0.6, edgecolor='black', linewidth=1)

# Stylizing Axes
ax1.set_ylabel('Annual Data Volume (TB)', fontsize=12, labelpad=15, fontstyle='italic')
# ax1.set_xlabel('The Passing Years', fontsize=12, labelpad=10)
ax1.set_xlabel('')
# ax1.legend(loc='upper left', frameon=False, ncol=2)



# 3. Secondary axis for cumulative line
ax2 = ax1.twinx()
ax2.plot(range(len(df['year'])), df['Cumulative Volume'],
         color=cumulative_color, marker='o', markersize=4, linewidth=2, label='Total Accumulation')

ax2.set_ylabel('Cumulative Data Volume (TB)', color=cumulative_color, fontsize=12, labelpad=15, fontstyle='italic')

# Cleaning up the spines (border)
for ax in [ax1, ax2]:
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    # ax.grid(axis='y', linestyle='--', alpha=0.3)

ax1.grid(axis='y', linestyle='--', alpha=0.3)

# add legend
legend_elements = ax1.get_legend_handles_labels()[0]
legend_elements.append(Line2D([0], [0], color='#222222', marker='o', label='Cumulative Total'))
ax1.legend(handles=legend_elements, loc='upper left', frameon=False,
           bbox_to_anchor=(0, 1.1), ncol=2, fontsize=9)
# Custom Title - Editorial style
plt.title('HySpex Data Volume By Context',
          fontsize=15, pad=40, fontweight='bold', loc='left')

plt.tight_layout()
# plt.show()
plt.savefig(f'{dir_in}/hyspex_breakdown_by_context.png', dpi=300)

#%%--------------------- HySpex, mjolnir and LiDAR ----------------------
df = pd.read_csv(f'{dir_in}/RemoteSensing_Data.csv')
df['Annual Total'] = df[['Mjolnir', 'VTOL LiDAR', 'HySpex']].sum(axis=1)
df['Cumulative Volume'] = df['Annual Total'].cumsum()


# 1. Setup New Yorker Style Elements
# Using serif fonts and a muted, sophisticated palette
plt.rcParams['font.family'] = 'serif'
plt.rcParams['axes.linewidth'] = 1.2
ny_colors = ['#5b7c8d', '#8ba8b7', '#cadbe3', '#94a3a3', '#5a5a5a']  # Muted blues/grays
cumulative_color = '#17202A'  # Deep charcoal ink

# 2. Plotting

fig, ax1 = plt.subplots(figsize=(10, 7), facecolor='#FDFCF0')  # Off-white paper background
ax1.set_facecolor('#FDFCF0')

# Stacked bar plot
df.plot(kind='bar', x='year', y=['Mjolnir', 'VTOL LiDAR', 'HySpex'],
        stacked=True, ax=ax1, color=ny_colors, width=0.6, edgecolor='black', linewidth=1)

# Stylizing Axes
ax1.set_ylabel('Annual Data Volume (TB)', fontsize=12, labelpad=15, fontstyle='italic')
# ax1.set_xlabel('The Passing Years', fontsize=12, labelpad=10)
ax1.set_xlabel('')
ax1.legend(loc='upper left', frameon=False, ncol=2)

# Custom Title - Editorial style
plt.title('Remote Sensing Data by Instrument\nAnnual vs. Cumulative Volume',
          fontsize=15, pad=20, fontweight='bold', loc='left')

# 3. Secondary axis for cumulative line
ax2 = ax1.twinx()
ax2.plot(range(len(df['year'])), df['Cumulative Volume'],
         color=cumulative_color, marker='o', markersize=4, linewidth=2, label='Total Accumulation')

ax2.set_ylabel('Cumulative Total (TB)', color=cumulative_color, fontsize=12, labelpad=15, fontstyle='italic')

# Cleaning up the spines (border)
for ax in [ax1, ax2]:
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.grid(axis='y', linestyle='--', alpha=0.3)

plt.tight_layout()
# plt.show()
plt.savefig(f'{dir_in}/RS_by_instrument.png', dpi=300)
#%%--------------------- Drone data -------------------------------------
df = pd.read_csv(f'{dir_in}/RemoteSensing_Data.csv')
df = df.loc[:, ['year', 'Mjolnir', 'VTOL LiDAR']]
df = df.dropna(subset=['Mjolnir'])
df.columns = ['year', 'Mjolnir UAV Hyperspectral', 'VTOL LiDAR']
df['Annual Total'] = df[['Mjolnir UAV Hyperspectral', 'VTOL LiDAR']].sum(axis=1)
df['Cumulative Volume'] = df['Annual Total'].cumsum()


# 1. Setup New Yorker Style Elements
# Using serif fonts and a muted, sophisticated palette
plt.rcParams['font.family'] = 'serif'
plt.rcParams['axes.linewidth'] = 1.2
ny_colors = ['#5b7c8d', '#8ba8b7', '#cadbe3', '#94a3a3', '#5a5a5a']  # Muted blues/grays
cumulative_color = '#17202A'  # Deep charcoal ink

# 2. Plotting

fig, ax1 = plt.subplots(figsize=(7, 4.9), facecolor='#FDFCF0')  # Off-white paper background
ax1.set_facecolor('#FDFCF0')

# Stacked bar plot
df.plot(kind='bar', x='year', y=['Mjolnir UAV Hyperspectral', 'VTOL LiDAR'],
        stacked=True, ax=ax1, color=ny_colors, width=0.6, edgecolor='black', linewidth=1)
# df.plot(kind='bar', x='year', y=['Mjolnir UAV Hyperspectral', 'VTOL LiDAR'],
#         stacked=False, ax=ax1, color=ny_colors, width=0.6, edgecolor='black', linewidth=1)
# Stylizing Axes
ax1.set_ylabel('Annual Data Volume (TB)', fontsize=12, labelpad=15, fontstyle='italic')
# ax1.set_xlabel('The Passing Years', fontsize=12, labelpad=10)
ax1.set_xlabel('')

# 3. Secondary axis for cumulative line
ax2 = ax1.twinx()
ax2.plot(range(len(df['year'])), df['Cumulative Volume'],
         color=cumulative_color, marker='o', markersize=4, linewidth=2, label='Total Accumulation')

ax2.set_ylabel('Cumulative Data Volume (TB)', color=cumulative_color, fontsize=12, labelpad=15, fontstyle='italic')

# Cleaning up the spines (border)
for ax in [ax1, ax2]:
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
ax1.grid(axis='y', linestyle='--', alpha=0.3)

# add legend
legend_elements = ax1.get_legend_handles_labels()[0]
legend_elements.append(Line2D([0], [0], color='#222222', marker='o', label='Cumulative Total'))
ax1.legend(handles=legend_elements, loc='upper left', frameon=False,
           bbox_to_anchor=(0, 1.1), ncol=2, fontsize=9)
# Custom Title - Editorial style
plt.title('Drone Data by Instrument',
          fontsize=15, pad=40, fontweight='bold', loc='left')
plt.tight_layout()
# plt.show()
plt.savefig(f'{dir_in}/drone_by_instrument2.png', dpi=300)
plt.close()
