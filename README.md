<!--
  CHRIST Campus Pulse
  README designed for GitHub: clickable navigation, expandable walkthroughs,
  and a Mermaid architecture diagram.
-->

<div align="center">

# 🟣 CHRIST Campus Pulse

### A smart campus monitoring, crowd analytics & SQLite-powered dashboard

Explore campus-space activity, compare occupancy patterns, and understand how crowd conditions vary by location and time.

[![Open live dashboard](https://img.shields.io/badge/🚀_Open-Live_Dashboard-7c5ce7?style=for-the-badge)](https://campus-pulse-smart-crowd-prediction.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Built_with-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License](https://img.shields.io/badge/Project-Academic_Prototype-64748b?style=for-the-badge)](#project-scope--disclaimer)

**[Launch dashboard](https://campus-pulse-smart-crowd-prediction.streamlit.app/) · [Browse source code](https://github.com/AmlanShanker/Campus-Pulse-Smart-Crowd-Prediction) · [Report an issue](https://github.com/AmlanShanker/Campus-Pulse-Smart-Crowd-Prediction/issues)**

</div>

---

## 🧭 Explore this project

| | Section | What you'll find |
|---|---|---|
| 🚀 | [Dashboard tour](#-dashboard-tour) | The five views and what each one shows |
| 🧠 | [How the analytics work](#-how-the-analytics-work) | Metrics, filters, and the historical-average approach |
| 🗃️ | [Data & SQLite](#️-data--sqlite) | Dataset, database initialization, and persistence notes |
| 🧰 | [Technology](#-technology-stack) | Libraries and tools used |
| ⚡ | [Run locally](#-run-locally) | Copy-and-paste setup commands |
| ☁️ | [Deployment](#️-deployment) | Streamlit Community Cloud setup |
| 🗂️ | [Project structure](#️-project-structure) | Key files and folders |
| ⚠️ | [Scope & disclaimer](#️-project-scope--disclaimer) | Important limitations of the prototype |

## 🚀 Dashboard tour

Open the **[live Campus Pulse dashboard](https://campus-pulse-smart-crowd-prediction.streamlit.app/)** and use the sidebar to adjust the observation period and selected campus locations. The metrics and visualizations respond to the selected filters.

<details>
<summary><strong>01 · Overview</strong> — campus-wide snapshot</summary>

- Average occupancy and share of high-crowd readings.
- Busiest location and number of selected locations.
- Daily average occupancy trends by location.
- Average capacity utilization and crowd-condition distribution.
- A short observation highlighting the busiest selected location.

</details>

<details>
<summary><strong>02 · Crowd intelligence</strong> — compare places and time slots</summary>

- Average occupancy by location and time slot.
- An animated time-slot replay showing how occupancy varies through the day.
- A location/time heatmap.
- Crowd-level counts and occupancy distributions by location.

</details>

<details>
<summary><strong>03 · Library</strong> — understand study-space patterns</summary>

- Average and peak occupancy.
- Estimated available seats and assumed capacity.
- Busiest and quietest average time slots.
- Weekly and daily utilization patterns.
- An expandable daily breakdown with CSV export.

</details>

<details>
<summary><strong>04 · Cafeteria</strong> — explore estimated queue patterns</summary>

- Average and peak estimated waiting time.
- Average occupancy alongside estimated wait.
- Waiting-time trends across the selected dates.

</details>

<details>
<summary><strong>05 · Conclusions</strong> — summarize the selected period</summary>

- Busiest and quietest selected locations.
- Peak and quietest time slots.
- Location occupancy ranking.
- Weekday versus weekend averages.
- Key findings and a location summary table.

</details>

## 🧠 How the analytics work

Campus Pulse applies filters to the selected observations and calculates descriptive statistics from the resulting records.

| Measure | Meaning |
|---|---|
| **Occupancy (%)** | Occupancy divided by the dataset's assumed capacity, multiplied by 100 |
| **Average occupancy** | Mean occupancy percentage for the selected records |
| **High-crowd share** | Percentage of selected records categorized as `High` |
| **Estimated waiting time** | Waiting-time value supplied by the demonstration dataset |
| **Estimated available seats** | Available-seat value supplied by the demonstration dataset |

### Crowd rating guide

| Average occupancy | Dashboard interpretation |
|---:|---|
| Below 40% | 🟢 Quiet |
| 40% to below 70% | 🟡 Moderate |
| 70% and above | 🔴 Busy |

### What “smart insights” means here

The dashboard summarizes historical observations by location and time slot. These are **descriptive historical averages**. The current implementation does not train a machine-learning model, generate a live forecast, or receive live campus sensor readings.

## 🗃️ Data & SQLite

The dashboard reads a bundled demonstration dataset and queries it through SQLite.

- **CSV source:** `data/christ_campus_pulse_data.csv`
- **SQLite file:** `data/campus_pulse.db`
- **SQLite table:** `readings`
- **Database module:** `db.py`

At startup, `db.py` creates the `data/` directory if needed, checks whether the `readings` table exists, and seeds or refreshes the table from the bundled CSV when the stored row count differs from the CSV row count. The app then queries the selected date range and locations from SQLite.

> [!IMPORTANT]
> The SQLite file is generated runtime data and is intentionally excluded from Git with `.gitignore`. Streamlit Community Cloud's local filesystem is not durable storage: a generated SQLite file can be lost when the app restarts or is redeployed. The bundled CSV is the reproducible source used to rebuild the demonstration database. Do not use this local SQLite setup as permanent storage for user-submitted or operational records.

### Data integrity & privacy note

The bundled records are synthetic demonstration data. They are not official CHRIST University telemetry, real student data, or measurements from live campus sensors. Location names, capacities, available seats, and waiting times are illustrative.

## 🧰 Technology stack

| Technology | Role |
|---|---|
| [Python](https://www.python.org/) | Application language |
| [Streamlit](https://streamlit.io/) | Interactive dashboard and filters |
| [Pandas](https://pandas.pydata.org/) | Data loading, transformation, and aggregation |
| [Plotly](https://plotly.com/python/) | Interactive charts and visualizations |
| [SQLite](https://www.sqlite.org/) | Local analytical data store |
| [GitHub](https://github.com/) | Source control |
| [Streamlit Community Cloud](https://share.streamlit.io/) | Hosted dashboard |

## ⚡ Run locally

**Prerequisite:** Python 3.10 or later.

<details open>
<summary><strong>Windows · PowerShell (VS Code terminal)</strong></summary>

Clone the repository:

```powershell
git clone https://github.com/AmlanShanker/Campus-Pulse-Smart-Crowd-Prediction.git
cd Campus-Pulse-Smart-Crowd-Prediction
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies and start the app:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

</details>

<details>
<summary><strong>macOS · Linux</strong></summary>

```bash
git clone https://github.com/AmlanShanker/Campus-Pulse-Smart-Crowd-Prediction.git
cd Campus-Pulse-Smart-Crowd-Prediction

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

</details>

Streamlit prints a local address, usually **http://localhost:8501**. Open it in your browser. On first launch, the application initializes the SQLite database from the bundled CSV.

### Optional: run quality checks

If the repository's development dependencies are installed:

```bash
python -m pip install -r requirements-dev.txt
python -m compileall -q app.py db.py
pytest -q
```

## ☁️ Deployment on Streamlit Community Cloud

1. Push the project to a GitHub repository.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
3. Create an app and select this repository.
4. Set the branch to `main`.
5. Set the main file path to `app.py`.
6. Deploy.

The app requires the source files, `requirements.txt`, and bundled CSV dataset to be present in the repository. Streamlit Community Cloud monitors the connected GitHub branch and deploys committed changes.

**Live app:** [campus-pulse-smart-crowd-prediction.streamlit.app](https://campus-pulse-smart-crowd-prediction.streamlit.app/)

> **Deployment note:** The app can initialize its SQLite database from the CSV when it starts, but the generated database is not persistent cloud storage. For durable records in a future version, connect a managed external database and keep credentials in Streamlit secrets rather than committing them to Git.

## 🗂️ Project structure

```text
Campus-Pulse-Smart-Crowd-Prediction/
├── app.py                         # Streamlit dashboard and visualizations
├── db.py                          # SQLite initialization and query helpers
├── data/
│   └── christ_campus_pulse_data.csv  # Bundled synthetic source dataset
├── tests/
│   └── test_dataset.py             # Dataset checks
├── .streamlit/
│   └── config.toml                 # Streamlit configuration
├── .gitignore                      # Excludes local DBs, secrets, and caches
├── requirements.txt                # Runtime dependencies
├── requirements-dev.txt            # Development/test dependencies
└── README.md
```

The generated `data/campus_pulse.db` file is intentionally not tracked by Git.

## 🧩 Application flow

The application processes data in this order:

1. **Bundled CSV dataset** — provides the synthetic demonstration records.
2. **db.py initializes SQLite** — creates or refreshes the local database from the CSV.
3. **SQLite readings table** — stores the records queried by the dashboard.
4. **Date and location filters** — narrow the records to the selected observation period and campus locations.
5. **Pandas aggregations** — calculate occupancy summaries and other descriptive metrics.
6. **Streamlit dashboard** — presents the filtered results.
7. **Plotly charts, KPIs and CSV export** — display the insights and let users export the relevant data.

## ⚠️ Project scope & disclaimer

CHRIST Campus Pulse is an independent academic prototype developed for the **MCA Python Programming course (MCA411-2)**.

- It is not an official CHRIST University system.
- It is not affiliated with, endorsed by, or operated by CHRIST University.
- It does not access real student records, live campus sensors, or official occupancy systems.
- All occupancy, capacity, seat availability, and waiting-time values are illustrative.
- Dashboard summaries describe the selected demonstration records; they should not be used for real-time decisions.

---

<div align="center">

**CHRIST Campus Pulse** · Built with Python, Streamlit, Pandas, Plotly & SQLite

[🚀 Open dashboard](https://campus-pulse-smart-crowd-prediction.streamlit.app/) · [⭐ View repository](https://github.com/AmlanShanker/Campus-Pulse-Smart-Crowd-Prediction)

</div>
