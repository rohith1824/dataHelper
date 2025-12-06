# Loads csv or excel files

import pandas as pd
from pathlib import Path

class DataLoader:
    SUPPORTED_FORMATS = {".csv", ".xlsx", ".xls"}

    @staticmethod
    def load(file_path: str) -> pd.DataFrame:
        '''
        Load a csv or excel file into a pandas DataFrame.
        
        Parameters
        ----------
        file_path : str
            Path to the csv or excel file.
        
        Returns
        -------
        pd.DataFrame
            DataFrame containing the data from the file.
        
        Raises
        ------
        ValueError
            If the file format is not supported.
        '''
        file_path = Path(file_path)
        
        # Check if file exists
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Check if file format is supported
        if file_path.suffix not in DataLoader.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")

        # Load the file
        if file_path.suffix == ".csv":
            return pd.read_csv(file_path)
        elif file_path.suffix in {".xlsx", ".xls"}:
            return pd.read_excel(file_path)
        
        
        
        
    