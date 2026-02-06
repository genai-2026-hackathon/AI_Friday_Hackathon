import pandas as pd
from typing import List
from datetime import datetime
import io


def export_to_excel(data: List[dict], filename: str = "export.xlsx") -> bytes:
    """
    Export data to Excel file
    
    Args:
        data: List of dictionaries to export
        filename: Output filename
        
    Returns:
        bytes: Excel file content
    """
    df = pd.DataFrame(data)
    
    # Create Excel file in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Data')
    
    output.seek(0)
    return output.getvalue()


def export_to_csv(data: List[dict]) -> str:
    """
    Export data to CSV string
    
    Args:
        data: List of dictionaries to export
        
    Returns:
        str: CSV content
    """
    df = pd.DataFrame(data)
    return df.to_csv(index=False)


def generate_policy_number() -> str:
    """Generate unique policy number"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    return f"POL-{timestamp}"


def format_currency(amount: float) -> str:
    """Format amount as currency"""
    return f"₹{amount:,.2f}"


def calculate_percentage(part: float, whole: float) -> float:
    """Calculate percentage"""
    if whole == 0:
        return 0.0
    return round((part / whole) * 100, 2)
