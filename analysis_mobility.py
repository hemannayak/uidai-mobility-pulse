import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os
from data_loader import load_all_data

sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

def save_plot(filename):
    if not os.path.exists('plots'):
        os.makedirs('plots')
    plt.tight_layout()
    plt.savefig(os.path.join('plots', filename), dpi=300)
    plt.close()
    print(f"Saved {filename}")

def calculate_mobility_metrics(enrolment, demographic):
    # Group by District for granular analysis
    # We focus on 18+ (Adults) as they are the primary workforce migrants
    
    # 1. Enrolment 18+ by District
    e_dist = enrolment.groupby(['state', 'district'])['age_18_greater'].sum().reset_index()
    e_dist.rename(columns={'age_18_greater': 'enrolments_18_plus'}, inplace=True)
    
    # 2. Demographic Updates 18+ by District
    # Note: Column is 'demo_age_17_' which corresponds to 18+ (since other is 5_17)
    d_dist = demographic.groupby(['state', 'district'])['demo_age_17_'].sum().reset_index()
    d_dist.rename(columns={'demo_age_17_': 'updates_18_plus'}, inplace=True)
    
    # 3. Merge
    mobility = pd.merge(e_dist, d_dist, on=['state', 'district'], how='outer').fillna(0)
    
    # 4. Calculate Mobility Intensity Index (MII)
    # MII = Updates / (Enrolments + 1) to handle zero enrolments (though unlikely for whole year)
    # We add a small smoothing factor
    mobility['MII'] = mobility['updates_18_plus'] / (mobility['enrolments_18_plus'] + 1)
    
    # Filter out low-volume noise (e.g., districts with < 100 interaction total)
    mobility = mobility[(mobility['enrolments_18_plus'] + mobility['updates_18_plus']) > 100]
    
    return mobility

def visualize_mobility_hotspots(mobility_df):
    print("Visualizing Mobility Hotspots...")
    
    # Top 20 Districts by MII (Highest relative churn)
    top_churn = mobility_df.sort_values(by='MII', ascending=False).head(20)
    
    plt.figure()
    sns.barplot(x='MII', y='district', data=top_churn, hue='state', dodge=False, palette='coolwarm')
    plt.title('Top 20 Districts by Mobility Intensity Index (Proxy for Migration/Churn)')
    plt.xlabel('Mobility Intensity (Updates per Enrolment)')
    plt.ylabel('District')
    # Move legend outside
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', title='State')
    save_plot('mobility_top_20_districts.png')
    
    # Scatter Plot: Volume vs Intensity
    plt.figure()
    # Log scale for volume as it spans orders of magnitude
    sns.scatterplot(
        data=mobility_df, 
        x='enrolments_18_plus', 
        y='updates_18_plus', 
        size='MII', 
        hue='MII',
        sizes=(20, 400),
        palette='viridis',
        alpha=0.7
    )
    plt.xscale('log')
    plt.yscale('log')
    plt.title('District Clustering: Enrolment Base vs Update Activity')
    plt.xlabel('Enrolment Volume (Log Scale)')
    plt.ylabel('Update Volume (Log Scale)')
    
    # Annotate top outliers
    outliers = mobility_df.sort_values('MII', ascending=False).head(5)
    for i, row in outliers.iterrows():
        plt.text(row['enrolments_18_plus'], row['updates_18_plus'], row['district'], 
                 fontsize=9, weight='bold')

    save_plot('mobility_scatter_clusters.png')

def visualize_state_flux(mobility_df):
    print("Visualizing State Level Flux...")
    
    state_grp = mobility_df.groupby('state')[['enrolments_18_plus', 'updates_18_plus']].sum()
    state_grp['MII_State'] = state_grp['updates_18_plus'] / (state_grp['enrolments_18_plus'] + 1)
    state_grp = state_grp.sort_values('MII_State', ascending=False).head(15)
    
    plt.figure()
    sns.barplot(x=state_grp['MII_State'], y=state_grp.index, palette='magma')
    plt.title('Top 15 States by Overall Mobility Intensity')
    plt.xlabel('Updates per Enrolment Ratio')
    save_plot('mobility_state_flux.png')

def plot_temporal_mobility_signals(demographic):
    print("Analyzing Temporal Mobility Signals...")
    # Daily trend of 18+ updates
    d_daily = demographic.groupby('date')['demo_age_17_'].sum()
    
    plt.figure()
    d_daily.plot(kind='line', color='crimson', linewidth=2)
    # Add rolling average
    d_daily.rolling(window=7).mean().plot(color='black', linestyle='--', label='7-Day Avg')
    
    plt.title('Temporal Mobility Signal: Daily Adult Demographic Updates')
    plt.xlabel('Date')
    plt.ylabel('Update Volume')
    plt.legend()
    save_plot('mobility_temporal_signal.png')

def main():
    enrolment, demographic, biometric = load_all_data()
    
    if enrolment is not None and demographic is not None:
        mobility_df = calculate_mobility_metrics(enrolment, demographic)
        
        visualize_mobility_hotspots(mobility_df)
        visualize_state_flux(mobility_df)
        plot_temporal_mobility_signals(demographic)
    else:
        print("Data load failed.")

if __name__ == "__main__":
    main()
