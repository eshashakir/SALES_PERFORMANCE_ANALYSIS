# Sales Performance Analysis Dashboard

A comprehensive full-stack application that uses Large Language Models (LLM) to analyze sales data and provide intelligent feedback on both individual sales representatives and overall team performance. Features a modern Streamlit frontend with beautiful UI and a powerful FastAPI backend.

## 🚀 Features

- **Modern Web Dashboard**: Beautiful Streamlit frontend with gradient styling and responsive design
- **LLM-Powered Analysis**: Uses OpenAI GPT-4 to generate concise, actionable insights
- **Individual Performance Analysis**: Detailed performance metrics and feedback for specific sales representatives
- **Team Performance Overview**: Comprehensive team-wide performance summaries and insights
- **Trend Analysis & Forecasting**: Performance trends analysis with forecasting capabilities

## 🏗️ Architecture

The system is built using a modular architecture:

- **FastAPI**: High-performance web framework for building APIs
- **OpenAI GPT-4**: Large Language Model for generating insights
- **Pandas**: Data manipulation and analysis
- **Uvicorn**: ASGI server for running the application

### 📁 Full Stack File Structure

```
sale/
├── README.md                              # Comprehensive documentation
├── main.py                                # FastAPI backend entry point
├── streamlit_app.py                       # Modern Streamlit frontend dashboard
├── run_dashboard.py                       # One-click launcher for both services
├── api_routes.py                          # API endpoints and route definitions
├── data_analyzer.py                       # Data processing and statistical analysis
├── llm_analyzer.py                        # LLM integration and prompt formatting
├── data_manager.py                        # Data loading and management utilities
├── requirements.txt                       # Python dependencies
└── sales_performance_datan_cleaned.csv    # Your cleaned sales data
```

### 🔧 Module Responsibilities

- **main.py**: FastAPI backend server setup and configuration
- **streamlit_app.py**: Modern web dashboard with beautiful UI and data visualization
- **run_dashboard.py**: One-click launcher for both backend and frontend services
- **api_routes.py**: All REST API endpoints and request/response handling
- **data_analyzer.py**: Statistical calculations and performance metrics
- **llm_analyzer.py**: OpenAI integration and concise prompt engineering
- **data_manager.py**: Data loading, validation, and format handling

## 📋 Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Required Python packages (see requirements.txt)

## 🛠️ Setup Instructions

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd sale
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root with your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
ENV=development
DEBUG=True
```

### 4. Prepare Sales Data

Ensure your sales data CSV file (`sales_performance_datan_cleaned.csv`) is in the project root with the following columns:

- `employee_id`: Unique identifier for sales representative
- `employee_name`: Name of the sales representative
- `created`: Timestamp when record was created
- `dated`: Date of the sales data
- `lead_taken`: Number of leads taken
- `tours_booked`: Number of tours booked
- `applications`: Number of applications received
- `revenue_confirmed`: Confirmed revenue amount
- Additional activity and performance metrics

### 5. Run the Application

#### 🚀 One-Click Launcher (Recommended)

```bash
python run_dashboard.py
```

This will start both the FastAPI backend and Streamlit frontend automatically.

#### Manual Setup (Alternative)

If you prefer to run services separately:

**Backend API:**

```bash
python main.py
```

The API will be available at `http://localhost:8000`

**Frontend Dashboard:**

```bash
streamlit run streamlit_app.py
```

The dashboard will be available at `http://localhost:8501`

#### Interactive Documentation

- **Dashboard**: `http://localhost:8501` (Modern UI with beautiful styling)
- **API Docs**: `http://localhost:8000/docs` (Swagger UI)
- **Alternative Docs**: `http://localhost:8000/redoc` (ReDoc)

## 📖 API Documentation

### Base URL

```
http://localhost:8000
```

#### Interactive API Documentation

Visit `http://localhost:8000/docs` for Swagger UI documentation with interactive testing capabilities.

### Using the Web Dashboard

The easiest way to test the application is through the modern Streamlit dashboard:

1. Run `python run_dashboard.py`
2. Open `http://localhost:8501` in your browser
3. Navigate through the different analysis views
4. All API endpoints are automatically called by the frontend

## 🔧 Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `ENV`: Environment setting (development/production)
- `DEBUG`: Enable debug mode (True/False)

## 📊 Performance Metrics

The system analyzes various performance metrics including:

- Lead generation and conversion rates
- Tour booking efficiency
- Application completion rates
- Revenue generation and trends
- Activity patterns (calls, texts)
- Close rates and deal values
- Seasonal performance patterns
