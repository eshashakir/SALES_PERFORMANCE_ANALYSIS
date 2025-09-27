"""
Data management and ingestion utilities for sales performance system
"""

import logging
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

class TimePeriod(str, Enum):
    weekly = "weekly"
    monthly = "monthly"
    quarterly = "quarterly"

@dataclass
class SalesData:
    df: pd.DataFrame
    
    def __post_init__(self):
        """Process and clean the data after initialization"""
        self.df['created'] = pd.to_datetime(self.df['created'])
        self.df['dated'] = pd.to_datetime(self.df['dated'])
        self.df = self.df.fillna(0)
    
    @classmethod
    def from_csv(cls, file_path: str):
        """Load data from CSV file"""
        df = pd.read_csv(file_path)
        return cls(df)
    
    @classmethod
    def from_json(cls, file_path: str):
        """Load data from JSON file"""
        df = pd.read_json(file_path)
        return cls(df)
    
    @classmethod
    def auto_load(cls, file_path: str):
        """Auto-detect file format and load data"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {file_path}")
        
        if path.suffix.lower() == '.csv':
            return cls.from_csv(file_path)
        elif path.suffix.lower() == '.json':
            return cls.from_json(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}. Supported formats: .csv, .json")

def load_sales_data():
    """Load sales data from available files, preferring cleaned data"""
    # Prefer cleaned data if available
    data_files = [
        "sales_performance_datan_cleaned.csv"  # Cleaned data (preferred)
    ]
    
    for file_path in data_files:
        if Path(file_path).exists():
            sales_data = SalesData.auto_load(file_path)
            is_cleaned = "cleaned" in file_path
            logger.info(f"Loaded sales data from {file_path}: {len(sales_data.df)} records, {sales_data.df['employee_id'].nunique()} employees {'(CLEANED)' if is_cleaned else ''}")
            return sales_data
    
    logger.error(f"No sales data file found. Tried: {', '.join(data_files)}")
    raise FileNotFoundError("Sales data file not found")