from data_loader import DataLoader
from data_cleaner import DataCleaner

def main():
    try:
        df = DataLoader.load("data.csv")
        print("Raw data:")
        print(df.head())

        cleaned_df, types = DataCleaner.clean(df)
        print("\nCleaned data:")
        print(cleaned_df)

        print("\nDetected types:")
        print(types)

        print(f"\nMissing values per column:\n{cleaned_df.isnull().sum()}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
