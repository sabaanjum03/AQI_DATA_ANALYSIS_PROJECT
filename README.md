# AQI360 – Air Quality Monitoring & Analytics Platform

AQI360 is a web-based air quality monitoring and analytics platform designed to analyze historical and daily air pollution data across multiple Indian cities. It provides interactive dashboards, pollutant comparisons, historical trends, monitoring station information and data quality analysis.

The platform helps users explore pollution patterns, understand pollutant concentrations and identify potentially suspicious measurements through an intuitive dashboard.

## Key Features

### 1. Overview Dashboard
- Displays overall air quality monitoring statistics.
- Shows database and backend connection status.
- Provides a centralized view of the platform.

### 2. City Analysis
- City-wise pollution analysis.
- Comparison of pollutant concentrations across cities.
- Interactive charts and data tables.

### 3. Pollutant Analysis
- Analysis of NO2, PM10 and PM2.5.
- Pollutant concentration comparisons.
- Statistical summaries and visualizations.

### 4. Historical Trends
- Historical pollution analysis from 2015 to 2024.
- Year-wise and month-wise pollution trends.
- City and pollutant filtering.
- Historical summary statistics.

### 5. Monitoring Stations
- Monitoring station information.
- Station-wise historical pollution analysis.
- City and station details.

### 6. Daily Pollution Analysis
- Daily pollutant observation analysis.
- City, pollutant and date-range filters.
- Comparison of average concentrations with reference limits.
- Daily observation records with pagination.

### 7. Data Quality Analysis
- Identification of missing measurements.
- Detection of negative pollutant concentrations.
- Duplicate record identification.
- Statistical outlier detection using the IQR method.
- Data quality summary and issue investigation.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite |
| Styling | CSS |
| Charts | Recharts |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM / SQL | SQLAlchemy |
| API Testing | Swagger UI / OpenAPI |
| Version Control | Git, GitHub |

## Dataset Information

The project uses historical air quality monitoring data containing:

- **Total observations:** 185,207
- **Monitoring stations:** 109
- **Cities:** 5
- **Pollutants:** 3
- **Historical period:** 2015–2024

Pollutants analyzed:
- NO2 – Nitrogen Dioxide
- PM10 – Particulate Matter 10
- PM2.5 – Fine Particulate Matter

Concentration measurements are represented in µg/m³.

## Project Structure

```text
AQI360/
│
├── backend/
│   └── app/
│       ├── routes/
│       │   ├── historical.py
│       │   ├── daily_analysis.py
│       │   └── data_quality.py
│       │
│       ├── database.py
│       └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.jsx
│   │   │   └── StatCard.jsx
│   │   │
│   │   ├── pages/
│   │   │   ├── Overview.jsx
│   │   │   ├── CityAnalysis.jsx
│   │   │   ├── PollutantAnalysis.jsx
│   │   │   ├── HistoricalTrends.jsx
│   │   │   ├── MonitoringStations.jsx
│   │   │   ├── DailyPollutionAnalysis.jsx
│   │   │   └── DataQuality.jsx
│   │   │
│   │   ├── services/
│   │   │   └── api.js
│   │   │
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   └── package.json
│
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or later
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AQI360
```

Replace the placeholder with your actual GitHub repository URL.

### 2. Backend Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

For Windows PowerShell:

```powershell
.venv\Scripts\Activate
```

Install the backend dependencies:

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-dotenv
```

Configure your PostgreSQL database connection in the `.env` file according to your backend database configuration.

Example:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/aqi360_db
```

Replace the example credentials with your own local database details.

Start the backend server from the project root:

```bash
uvicorn backend.app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open a new terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Modules

The backend provides REST API endpoints for different analytical modules.

| Endpoint | Description |
|---|---|
| `/api/health` | Backend health status |
| `/api/cities/` | Retrieve available cities |
| `/api/pollutants/` | Retrieve pollutants |
| `/api/stations/` | Retrieve monitoring stations |
| `/api/historical/summary` | Historical summary |
| `/api/historical/trends` | Year-wise historical trends |
| `/api/historical/monthly-trends` | Monthly pollution trends |
| `/api/historical/city/{city_name}` | City historical analysis |
| `/api/historical/station/{station_id}` | Station historical analysis |
| `/api/analysis/daily-pollution` | Daily pollution observations |
| `/api/analysis/daily-pollution/summary` | Daily pollution summary |
| `/api/quality/summary` | Data quality statistics |
| `/api/quality/issues` | Identify suspicious records |

## Data Quality Methodology

AQI360 uses several checks to investigate data quality:

- Missing value detection using NULL checks.
- Negative concentration detection.
- Duplicate identification based on station, pollutant and collection timestamp.
- Outlier detection using the Interquartile Range (IQR) method.

Outlier detection uses the following limits:

**Lower Bound:**

Q1 − 1.5 × IQR

**Upper Bound:**

Q3 + 1.5 × IQR

Where:

IQR = Q3 − Q1

These checks identify potentially suspicious observations. They do not automatically modify or delete original database records.

## Future Enhancements

- City-wise pollution hotspot mapping.
- Machine learning-based pollution forecasting.
- Advanced interactive geospatial visualizations.
- Automated data quality reporting.
- Cloud deployment and production monitoring.

## Project Objective

The primary objective of AQI360 is to transform historical and daily air quality monitoring data into meaningful analytical insights through interactive visualizations, statistical analysis and data quality checks.

The platform demonstrates the integration of frontend development, backend API development, relational database management and data analytics in a real-world environmental monitoring application.

---

**Project:** AQI360 – Air Quality Monitoring & Analytics Platform  
**Domain:** Data Analytics / Environmental Analytics  
**Frontend:** React.js  
**Backend:** FastAPI  
**Database:** PostgreSQL