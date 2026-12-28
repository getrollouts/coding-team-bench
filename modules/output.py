"""Output module: writing CSV files."""
import pandas as pd


def write_csv(path, df, columns=None):
    """Write a DataFrame to CSV with proper formatting.
    
    - UTF-8, CSV with header, comma separated, \n line endings, no index
    - Amounts with exactly 2 decimals and dot
    - Dates as YYYY-MM-DD
    """
    if df is None or df.empty:
        if columns:
            pd.DataFrame(columns=columns).to_csv(path, index=False, lineterminator='\n')
        else:
            pd.DataFrame().to_csv(path, index=False, lineterminator='\n')
        return
    
    df = df.copy()
    
    # Format amounts (columns that should have 2 decimals)
    amount_cols = [c for c in df.columns if 'fee' in c.lower() or 'amount' in c.lower() or 
                   c.lower() in ['discount', 'family_reduction']]
    
    for col in amount_cols:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: f"{float(x):.2f}" if pd.notna(x) else "")
    
    if columns:
        # Reorder columns
        df = df[columns]
    
    df.to_csv(path, index=False, lineterminator='\n')
