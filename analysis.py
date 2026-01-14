import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from data_loader import load_all_data

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

def save_plot(filename):
    if not os.path.exists('plots'):
        os.makedirs('plots')
    plt.tight_layout()
    plt.savefig(os.path.join('plots', filename))
    plt.close()
    print(f"Saved {filename}")

def analyze_temporal(enrolment, demographic, biometric):
    print("Performing Temporal Analysis...")
    
    # Aggregate by date
    e_daily = enrolment.groupby('date')[['age_0_5', 'age_5_17', 'age_18_greater']].sum().sum(axis=1)
    d_daily = demographic.groupby('date')[['demo_age_5_17', 'demo_age_17_']].sum().sum(axis=1)
    b_daily = biometric.groupby('date')[['bio_age_5_17', 'bio_age_17_']].sum().sum(axis=1)
    
    # Plot Total Activity Trends
    plt.figure()
    plt.plot(e_daily.index, e_daily.values, label='Enrolments')
    plt.plot(d_daily.index, d_daily.values, label='Demographic Updates')
    plt.plot(b_daily.index, b_daily.values, label='Biometric Updates')
    plt.title('Daily Volume: Enrolment, Demographic & Biometric Updates (2025)')
    plt.xlabel('Date')
    plt.ylabel('Volume')
    plt.legend()
    save_plot('temporal_trends_total.png')
    
    # Monthly Trends (Seasonality)
    e_monthly = e_daily.resample('ME').sum()
    d_monthly = d_daily.resample('ME').sum()
    b_monthly = b_daily.resample('ME').sum()
    
    plt.figure()
    width = 20
    plt.bar(e_monthly.index - pd.Timedelta(days=10), e_monthly.values, width=width, label='Enrolments')
    plt.bar(d_monthly.index, d_monthly.values, width=width, label='Demographic Updates')
    plt.bar(b_monthly.index + pd.Timedelta(days=10), b_monthly.values, width=width, label='Biometric Updates')
    plt.title('Monthly Activity Volume (2025)')
    plt.xlabel('Month')
    plt.ylabel('Volume')
    plt.legend()
    save_plot('monthly_trends_bar.png')

def analyze_geographic(enrolment, demographic, biometric):
    print("Performing Geographic Analysis...")
    
    # Enrolment by State
    e_state = enrolment.groupby('state')[['age_0_5', 'age_5_17', 'age_18_greater']].sum().sum(axis=1).sort_values(ascending=False).head(10)
    
    plt.figure()
    sns.barplot(x=e_state.values, y=e_state.index, palette='viridis')
    plt.title('Top 10 States by Total Enrolment')
    plt.xlabel('Enrolment Count')
    save_plot('top_10_states_enrolment.png')
    
    # Updates Intensity (Updates / Enrolment Ratio per State) - A bit tricky if enrolments are low in established states
    # Instead, let's look at Demographic Updates by State
    d_state = demographic.groupby('state')[['demo_age_5_17', 'demo_age_17_']].sum().sum(axis=1).sort_values(ascending=False).head(10)
    
    plt.figure()
    sns.barplot(x=d_state.values, y=d_state.index, palette='magma')
    plt.title('Top 10 States by Demographic Updates')
    plt.xlabel('Update Count')
    save_plot('top_10_states_demo_update.png')

def analyze_age_groups(enrolment):
    print("Performing Age Group Analysis...")
    
    totals = enrolment[['age_0_5', 'age_5_17', 'age_18_greater']].sum()
    
    plt.figure(figsize=(8, 8))
    plt.pie(totals, labels=['0-5 Years', '5-17 Years', '18+ Years'], autopct='%1.1f%%', colors=['#ff9999','#66b3ff','#99ff99'])
    plt.title('Enrolment Distribution by Age Group')
    save_plot('age_group_distribution.png')

def main():
    enrolment, demographic, biometric = load_all_data()
    
    if enrolment is not None:
        analyze_temporal(enrolment, demographic, biometric)
        analyze_geographic(enrolment, demographic, biometric)
        analyze_age_groups(enrolment)
    else:
        print("Failed to load data")

if __name__ == "__main__":
    main()
