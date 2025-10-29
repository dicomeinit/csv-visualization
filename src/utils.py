import pandas as pd
from typing import Dict, Optional
from enum import Enum


class DataFrameValidator:
    @staticmethod
    def get_validation_report(df: pd.DataFrame) -> Dict:
        report = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'info': {
                'rows': len(df),
                'columns': len(df.columns),
                'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024 * 1024),
            }
        }

        if df is None or df.empty:
            report['is_valid'] = False
            report['errors'].append("DataFrame is empty or None")
            return report

        if len(df.columns) == 0:
            report['is_valid'] = False
            report['errors'].append("DataFrame has no columns")
            return report

        if df.duplicated().any():
            n_duplicates = df.duplicated().sum()
            report['warnings'].append(f"Found {n_duplicates} duplicates")

        missing_stats = df.isnull().sum()
        if missing_stats.any():
            high_missing = missing_stats[missing_stats > len(df) * 0.5]
            if not high_missing.empty:
                report['warnings'].append(f"High missing values: {high_missing.to_dict()}")

        return report


class ColumnDetector:
    
    KEYWORDS = {
        'region': ['область', 'обл', 'регіон', 'region', 'oblast'],
        'district': ['район', 'р-н', 'місто', 'м.', 'district', 'city'],
        'value': ['значення', 'сума', 'кількість', 'value', 'amount', 'count']
    }

    @classmethod
    def suggest_columns(cls, df: pd.DataFrame) -> Dict[str, Optional[str]]:
        suggestions = {'region': None, 'district': None, 'value': None}

        for col in df.columns:
            col_lower = str(col).lower()
            for col_type, keywords in cls.KEYWORDS.items():
                if any(keyword in col_lower for keyword in keywords):
                    if suggestions[col_type] is None:
                        suggestions[col_type] = col

        numeric_cols = df.select_dtypes(include=['number']).columns
        text_cols = df.select_dtypes(exclude=['number']).columns
        
        if not suggestions['value'] and len(numeric_cols) > 0:
            suggestions['value'] = numeric_cols[0]

        if not suggestions['region'] and len(text_cols) > 0:
            suggestions['region'] = text_cols[0]

        if not suggestions['district'] and len(text_cols) > 1:
            suggestions['district'] = text_cols[1]

        return suggestions


class DataAggregator:
    
    class AggregationType(Enum):
        SUM = ("sum", "Сума")
        MEAN = ("mean", "Середнє")
        MEDIAN = ("median", "Медіана")
        COUNT = ("count", "Кількість")
        MAX = ("max", "Максимум")
        MIN = ("min", "Мінімум")

        @property
        def func_name(self):
            return self.value[0]

        @property
        def display_name(self):
            return self.value[1]


class GoogleDriveHelper:
    
    @staticmethod
    def extract_file_id(url: str) -> Optional[str]:
        import re
        
        patterns = [
            r"drive\.google\.com/file/d/([a-zA-Z0-9_-]+)",
            r"[?&]id=([a-zA-Z0-9_-]+)"
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    @staticmethod
    def build_direct_url(url: str) -> Optional[str]:
        file_id = GoogleDriveHelper.extract_file_id(url)
        if file_id:
            return f"https://drive.google.com/uc?export=download&id={file_id}"
        return None


def log_execution_time(func):
    def wrapper(*args, **kwargs):
        import time
        start_time = time.time()
        result = func(*args, **kwargs)
        execution_time = time.time() - start_time
        print(f"{func.__name__} executed in {execution_time:.2f} seconds")
        return result
    return wrapper
