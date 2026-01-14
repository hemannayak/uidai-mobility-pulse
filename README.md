# UIDAI Aadhaar Data Hackathon 2026: Internal Mobility Trends

## 📄 Abstract
This project presents a **proxy-based analytical framework** to examine internal mobility trends in India using aggregated Aadhaar demographic update data. By defining a **"Mobility Intensity Index" (MII)**, we identify districts and states experiencing high demographic churn, serving as a rapid-response signal for migration and population shifts.

## 📂 Project Structure
```
├── Datasets/               # Source UIDAI Datasets
├── plots/                  # Generated Visualizations
├── analysis_mobility.py    # Main Analysis Script (Python)
├── data_loader.py          # Data Loading Utility
├── mobility_analysis.ipynb # Presentation Notebook (Final Report)
├── requirements.txt        # Python Dependencies
└── README.md               # Project Documentation
```

## 🚀 Setup & Execution

### 1. Prerequisites
- Python 3.8+
- Recommended: Virtual Environment

### 2. Installation
```bash
pip install -r requirements.txt
```

### 3. Running the Analysis
To generate the visualizations and mobility metrics:
```bash
python3 analysis_mobility.py
```
This will populate the `plots/` directory with:
- `mobility_top_20_districts.png`: Top Churn Districts.
- `mobility_scatter_clusters.png`: Volume vs. Intensity Analysis.
- `mobility_temporal_signal.png`: Time-series signal of updates.

To view the full narrative report, open `mobility_analysis.ipynb` in Jupyter or VS Code.

### 4. Real-Time Dashboard (Advanced)
To launch the interactive District Collector Dashboard:
```bash
streamlit run dashboard.py
```
This enables:
- Real-time district comparison.
- 30-Day Administrative Demand Forecasting.

## 🛠️ Methodology

### Core Metric: Mobility Intensity Index (MII)
We calculate the ratio of **Adult Demographic Updates** to **Adult Enrolments** to normalize for population size.

$$ \text{MII} = \frac{\text{Demographic Updates (18+)}}{\text{Enrolments (18+)} + 1} $$

- **High MII**: Indicates a region with high inward/outward movement or high administrative churn (e.g., Transit Hubs).
- **Low MII**: Indicates a stable, settled population.

## 📊 Key Findings
- **Urban Centers**: Major metropolitan districts show consistently high MII scores, validating the proxy.
### 🛡️ Disclaimer
> *This framework identifies indicative indicator mobility signals based on administrative metadata and does not attempt to measure individual migration events. It is a decision-support tool for trend analysis.*

## 🔮 Future Roadmap (Implemented)
- **Time-Series Forecasting Engine**: Switched to **Holt-Winters** for transparency and explainability over "black-box" ML.
- **Operational Dashboard**: Real-time monitoring for district administrators.
- **Decision Intelligence**: Regions with **MII > 1.25** are flagged for proactive resource allocation (Biometric Kits/Staffing).

## 🚀 Key Differentiators
1. **Metric Innovation**: MII (Mobility Intensity Index) normalizes volume against population size to reveal *behavior*, not just magnitude.
2. **Prescriptive Analytics**: Shifts from "What happened?" to "Where do we allocate resources next month?".
3. **Operational Utility**: Solves a specific bureaucratic problem: Resource Optimization.

## 🛠️ Tech Stack
- **Python**: Core Logic
- **Streamlit**: Interactive Dashboard
- **Plotly**: Advanced Visualization
- **Holt-Winters**: Time-Series Forecasting

## 📜 License
Hackathon Submission - Compliance with UIDAI T&C.
