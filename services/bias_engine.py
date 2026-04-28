import pandas as pd
import numpy as np
from fairlearn.metrics import demographic_parity_difference

def analyze_bias(df: pd.DataFrame, target_col: str, sensitive_col: str):
    # Clean data
    df = df.dropna(subset=[target_col, sensitive_col])
    
    # Get unique groups
    groups = df[sensitive_col].unique().tolist()
    
    # Calculate bias score
    try:
        bias_score = abs(demographic_parity_difference(
            df[target_col],
            sensitive_features=df[sensitive_col]
        ))
    except Exception:
        # Fallback: manual calculation
        group_rates = {}
        for group in groups:
            mask = df[sensitive_col] == group
            rate = df.loc[mask, target_col].mean()
            group_rates[str(group)] = round(float(rate), 3)
        
        rates = list(group_rates.values())
        bias_score = max(rates) - min(rates)
        
        return {
            "bias_score": round(bias_score, 3),
            "bias_level": get_bias_level(bias_score),
            "affected_groups": group_rates,
            "total_rows": len(df),
            "groups_found": groups
        }
    
    # Per-group rates
    group_rates = {}
    for group in groups:
        mask = df[sensitive_col] == group
        rate = df.loc[mask, target_col].mean()
        group_rates[str(group)] = round(float(rate), 3)
    
    return {
        "bias_score": round(float(bias_score), 3),
        "bias_level": get_bias_level(bias_score),
        "affected_groups": group_rates,
        "total_rows": len(df),
        "groups_found": [str(g) for g in groups]
    }

def get_bias_level(score: float) -> str:
    if score < 0.1:
        return "Low"
    elif score < 0.2:
        return "Moderate"  
    elif score < 0.4:
        return "High"
    else:
        return "Critical"

def debias_dataset(df: pd.DataFrame, sensitive_col: str) -> pd.DataFrame:
    """Simple reweighting debiasing"""
    group_counts = df[sensitive_col].value_counts()
    max_count = group_counts.max()
    
    balanced_dfs = []
    for group in group_counts.index:
        group_df = df[df[sensitive_col] == group]
        oversampled = group_df.sample(
            n=int(max_count), 
            replace=True, 
            random_state=42
        )
        balanced_dfs.append(oversampled)
    
    return pd.concat(balanced_dfs).sample(frac=1, random_state=42)