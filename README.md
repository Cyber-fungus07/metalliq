# Metalliq - Global Trade of Valuable Metals

Interactive analytics dashboard tracking global trade flows, bilateral networks, price trends, and country profiles for precious, industrial, and battery metals (Gold, Silver, Platinum, Palladium, Copper, Lithium, Cobalt, and Rare Earth Elements).

**Live App:** [metalliq.onrender.com](https://metalliq.onrender.com)

## Tech Stack

- **Framework:** [Streamlit](https://streamlit.io/)
- **Data & Computation:** Python, Pandas, NumPy, PyArrow
- **Visualization:** Plotly, PyVis, NetworkX
- **Data Standards:** PyCountry, GeoJSON

---

## Run Locally

### 1. Clone the Repository
```bash
git clone https://github.com/Cyber-fungus07/metalliq.git
cd metalliq
```

### 2. Set Up a Virtual Environment
```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. (Optional) Fetch or Preprocess Data
The repository includes preprocessed datasets in `data/processed/`. To regenerate data locally:

```bash
# Generate synthetic dataset offline (no API key needed)
python3 scripts/download_data.py --synthetic

# Run ETL pipeline to produce Parquet files
python3 scripts/preprocess.py
```

### 5. Launch the Dashboard
```bash
# With .venv activated (or use ./.venv/bin/streamlit run app.py)
streamlit run app.py
```

The application will be available at `http://localhost:8501`.

