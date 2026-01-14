import os
import pandas as pd
import glob

DATA_DIR = 'Datasets'

def load_dataset(category):
    """
    Loads and merges all CSV files for a specific category (enrolment, demographic, biometric).
    """
    path = os.path.join(DATA_DIR, f'api_data_aadhar_{category}')
    all_files = glob.glob(os.path.join(path, "*.csv"))
    
    if not all_files:
        print(f"No files found for {category} in {path}")
        return None
    
    print(f"Loading {len(all_files)} files for {category}...")
    
    df_list = []
    for filename in all_files:
        try:
            df = pd.read_csv(filename)
            df_list.append(df)
        except Exception as e:
            print(f"Error reading {filename}: {e}")
            
    if not df_list:
        return None
        
    final_df = pd.concat(df_list, axis=0, ignore_index=True)
    
    # Standard Date Parsing
    if 'date' in final_df.columns:
        # formats might be mixed, but usually dd-mm-yyyy or yyyy-mm-dd. 
        # based on head output: 02-03-2025 (dd-mm-yyyy)
        final_df['date'] = pd.to_datetime(final_df['date'], format='%d-%m-%Y', errors='coerce')
    
    return final_df

def load_all_data():
    print("Starting data loading...")
    
    enrolment_df = load_dataset('enrolment')
    demographic_df = load_dataset('demographic')
    biometric_df = load_dataset('biometric')
    
    print("\nData Loading Complete.")
    
    if enrolment_df is not None:
        print(f"Enrolment Data: {enrolment_df.shape}")
        print(enrolment_df.head(2))
    
    if demographic_df is not None:
        print(f"Demographic Data: {demographic_df.shape}")
        print(demographic_df.head(2))
        
    if biometric_df is not None:
        print(f"Biometric Data: {biometric_df.shape}")
        print(biometric_df.head(2))
        
    return enrolment_df, demographic_df, biometric_df

if __name__ == "__main__":
    load_all_data()
