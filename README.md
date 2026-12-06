# DataShield – Data Quality Management Platform

DataShield is a web-based data quality management platform built with Python and Flask. It allows users to upload CSV and Excel datasets, analyze data quality, identify common data issues, clean datasets, and compare analysis results through an interactive dashboard.

The goal of DataShield is to simplify the process of identifying and improving data quality.

## Features

- **Dataset Upload:** Upload CSV and Excel files.
- **Data Quality Analysis:** Evaluate datasets and generate quality scores.
- **Data Validation:** Detect duplicate rows, missing values, invalid email addresses, and invalid ages.
- **Data Cleaning:** Remove duplicates, handle missing values, and normalize email addresses.
- **Data Visualization:** Display analysis results using interactive charts.
- **Analysis History:** Store and review previous dataset analyses.
- **Dataset Comparison:** Compare multiple datasets and their quality scores.
- **Cleaned Dataset Export:** Download cleaned datasets as CSV files.
- **Dashboard Statistics:** View overall dataset statistics and quality metrics.
- **File Security:** Enforce upload size and dataset dimension limits.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| Pandas | Data processing and analysis |
| SQLite | Database management |
| HTML5 | Application structure |
| CSS3 | User interface and styling |
| JavaScript | Frontend functionality |
| Chart.js | Data visualization |

## Application Workflow

1. Upload a CSV or Excel dataset.
2. DataShield processes and analyzes the uploaded data.
3. The validation engine identifies potential data quality issues.
4. A quality score and analysis results are generated.
5. Users can clean the dataset and download the improved version.
6. Previous analyses can be reviewed and compared.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Jetmir2001/DataShield.git
cd DataShield
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

Navigate to the backend folder if necessary and run:

```bash
python app.py
```

Open the local address displayed in your terminal, usually:

`http://127.0.0.1:5000`

## Project Structure

```text
DataShield/
│
├── backend/
│   ├── app.py
│   ├── validator.py
│   ├── cleaner.py
│   └── database.py
│
├── templates/
│   ├── index.html
│   ├── history.html
│   ├── analysis_details.html
│   └── compare.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── uploads/
├── requirements.txt
└── README.md
```

## Future Improvements

- User authentication and account management.
- Additional data validation rules.
- Support for more file formats.
- Advanced data quality reporting.
- Cloud deployment and online access.

## Author

**Jetmir2001**

GitHub: https://github.com/Jetmir2001

---

*DataShield – Upload, analyze and improve your spreadsheet data.*<img width="1915" height="902" alt="Screenshot 2026-12-06 112818" src="https://github.com/user-attachments/assets/a8808f50-e614-46f9-bafb-add27489e50d" />
<img width="1918" height="906" alt="Screenshot 2026-12-06 112739" src="https://github.com/user-attachments/assets/e77b99ab-03c5-4171-b42f-fa37cfcd63fd" />
<img width="1913" height="910" alt="Screenshot 2026-12-06 112717" src="https://github.com/user-attachments/assets/78986829-9cc9-4684-9bb8-2250c6cff3ed" />



