# Cleans up data and prepares it for analysis

import pandas as pd
import numpy as np

class DataCleaner:
    @staticmethod
    # Standardize column names by removing special characters and converting to lowercase
    def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(" ", "_")
            .str.replace(r"[^a-zA-Z0-9_]", "", regex=True)
        )

        return df
    
    @staticmethod
    def _is_boolean_column(series: pd.Series) -> bool:
        """Check if a column contains boolean-like values (including string 'True'/'False')."""
        if pd.api.types.is_bool_dtype(series):
            return True
        
        # Check for string boolean values
        if series.dtype == object:
            non_null = series.dropna().astype(str).str.lower().unique()
            boolean_values = {'true', 'false', '1', '0', 'yes', 'no'}
            return len(non_null) > 0 and set(non_null).issubset(boolean_values)
        
        return False

    @staticmethod
    def _is_date_column(series: pd.Series) -> bool:
        """Check if a column looks like it contains date values."""
        if pd.api.types.is_datetime64_any_dtype(series):
            return True
        
        # Only attempt date parsing on object (string) columns
        if series.dtype != object:
            return False
        
        # Sample non-null values to check for date patterns
        non_null = series.dropna()
        if len(non_null) == 0:
            return False
        
        # Try parsing a sample - if most succeed, it's likely a date column
        sample = non_null.head(10)
        try:
            parsed = pd.to_datetime(sample, errors='coerce')
            success_rate = parsed.notna().sum() / len(sample)
            return success_rate >= 0.8
        except Exception:
            return False

    @staticmethod
    # Detect column types
    def detect_column_types(df: pd.DataFrame) -> dict:
        types = {
            "numeric": [],
            "categorical": [],
            "datetime": [],
            "boolean": [],
            "other": [],
        }

        # Place columns in appropriate type categories
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                types["numeric"].append(col)
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                types["datetime"].append(col)
            elif DataCleaner._is_boolean_column(df[col]):
                types["boolean"].append(col)
            elif pd.api.types.is_categorical_dtype(df[col]) or df[col].dtype == object:
                # Treat object columns as categorical (e.g., names, labels)
                types["categorical"].append(col)
            else:
                types["other"].append(col)
        
        return types

    @staticmethod
    # Convert columns to datetime if possible
    def convert_dates(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        for col in df.columns:
            # Only attempt date conversion on object (string) columns
            if df[col].dtype == object and DataCleaner._is_date_column(df[col]):
                try:
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                except Exception:
                    pass
        return df

    @staticmethod
    def _convert_boolean_column(series: pd.Series) -> pd.Series:
        """Convert a column with boolean-like values to actual boolean dtype."""
        if pd.api.types.is_bool_dtype(series):
            return series
        
        # Map string values to boolean
        bool_map = {
            'true': True, 'false': False,
            '1': True, '0': False,
            'yes': True, 'no': False,
        }
        return series.astype(str).str.lower().map(bool_map)

    @staticmethod
    # Handle missing values
    def handle_missing_values(df: pd.DataFrame, types: dict) -> pd.DataFrame:
        df = df.copy()

        # Numeric → fill with median
        for col in types["numeric"]:
            df[col] = df[col].fillna(df[col].median())

        # Categorical → fill with mode
        for col in types["categorical"]:
            if df[col].nunique() > 0:
                df[col] = df[col].fillna(df[col].mode().iloc[0])

        # Dates → fill with previous value
        for col in types["datetime"]:
            df[col] = df[col].ffill()

        # Boolean → convert to actual boolean and fill with False
        for col in types["boolean"]:
            bool_series = DataCleaner._convert_boolean_column(df[col])
            df[col] = np.where(bool_series.isna(), False, bool_series).astype(bool)
        
        return df

    @staticmethod
    # Full cleaning pipeline
    def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
        """
        Full cleaning pipeline. Returns cleaned df + type summary.
        """
        df = DataCleaner.standardize_column_names(df)
        df = DataCleaner.convert_dates(df)

        types = DataCleaner.detect_column_types(df)
        df = DataCleaner.handle_missing_values(df, types)

        return df, types
