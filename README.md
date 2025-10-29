# CSV Data Visualization Tool

A simple tool for visualizing CSV data as bar charts with Google Drive support.

## ✨ Features

- **Auto-loading** - automatically loads `data/input_data.csv` if file exists in the project folder
- **Google Drive support** - use shared links to CSV files from Google Drive
- **Local files** - upload CSV files from your computer
- **Interactive charts** - create bar charts with customizable settings

## Quick Start

### Automatic setup
```bash
./run.sh
```

### Manual setup
```bash
python3 -m venv venv

source venv/bin/activate  # On Windows: venv\Scripts\activate

pip install -r requirements.txt

streamlit run app.py
```

Open your browser at `http://localhost:8501`

## Usage

1. **Automatic** - app loads `data/input_data.csv` if file exists in the project folder
2. **Google Drive** - paste shared link to CSV from Google Drive
3. **Local file** - upload CSV file from your computer
4. Select columns for visualization
5. Configure aggregation type and analysis mode
6. View interactive bar chart

## Test Data

Use the link from the assignment:
https://drive.google.com/file/d/1RqSxVn5vw5hEzqExH6UoXPG4eA-zOxm2/view?usp=sharing

Or use the local file `data/input_data.csv` (included in the project).
