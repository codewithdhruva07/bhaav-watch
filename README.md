BhaavWatch

A Multilingual Voice-First Purchase Management and Price Intelligence Platform for India's Small Businesses and Kirana Stores

Project Overview

BhaavWatch is a purchase management and price intelligence platform designed to help small businesses and Kirana stores record purchases, monitor expenses, analyse supplier prices, and make better purchasing decisions.

Key Features

- Voice-based purchase management.
- Purchase history and filtering.
- Business dashboard.
- Monthly expenditure analysis.
- Supplier-wise expenditure reports.
- Product-wise expenditure reports.
- Price assessment insights.
- SQLite database for storing purchase records.
- Interactive charts and visualisations.

Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Plotly
- Docker
- Pytest

Project Structure

- "backend/" – Backend calculations and report engine.
- "database/" – Database connection, schema and storage.
- "frontend/" – Dashboard and financial report pages.
- "tests/" – Database and report testing.
- "app.py" – Main application entry point.
- "Dockerfile" – Docker image configuration.
- "docker-compose.yml" – Container configuration.
- "requirements.txt" – Python dependencies.

Running the Project

Install dependencies:

pip install -r requirements.txt

Run the application:

python -m streamlit run app.py

Running Tests

python -m pytest -v

Running with Docker

docker compose up -d --build

Open the application at:

"http://localhost:8501"

Database

The project uses SQLite to store purchase records, supplier information and price assessment results.

Member 3 Contribution

Database management, business dashboard development, purchase history, financial reporting, expenditure analysis, database testing and Docker configuration.