"""
Data analysis and processing utilities for sales performance system
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

class DataAnalyzer:
    """Handles data processing and statistical analysis"""
    
    @staticmethod
    def get_individual_stats(df: pd.DataFrame, rep_id: int) -> Dict:
        """Calculate statistics for individual representative"""
        rep_data = df[df['employee_id'] == rep_id]
        
        if rep_data.empty:
            raise ValueError(f"No data found for representative ID: {rep_id}")
        
        # Weekly activity columns
        text_cols = ['mon_text', 'tue_text', 'wed_text', 'thur_text', 'fri_text', 'sat_text', 'sun_text']
        call_cols = ['mon_call', 'tue_call', 'wed_call', 'thur_call', 'fri_call', 'sat_call', 'sun_call']
        
        # Find most active days
        daily_texts = rep_data[text_cols].sum()
        daily_calls = rep_data[call_cols].sum()
        
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        most_active_text_day = days[daily_texts.argmax()]
        most_active_call_day = days[daily_calls.argmax()]
        
        return {
            'total_records': int(len(rep_data)),
            'avg_leads': float(rep_data['lead_taken'].mean()),
            'avg_tours': float(rep_data['tours_booked'].mean()),
            'avg_applications': float(rep_data['applications'].mean()),
            'total_revenue': float(rep_data['revenue_confirmed'].sum()),
            'avg_tours_per_lead': float(rep_data['tours_per_lead'].mean()),
            'avg_apps_per_tour': float(rep_data['apps_per_tour'].mean()),
            'avg_close_rate': float(rep_data['avg_close_rate_30_days'].mean()),
            'most_active_text_day': most_active_text_day,
            'most_active_call_day': most_active_call_day,
            'max_texts': int(daily_texts.max()),
            'max_calls': int(daily_calls.max()),
            'avg_daily_texts': float(rep_data[text_cols].sum(axis=1).mean()),
            'avg_daily_calls': float(rep_data[call_cols].sum(axis=1).mean()),
            'recent_close_rate': float(rep_data['avg_close_rate_30_days'].iloc[-1] if not rep_data.empty else 0),
            'recent_deal_value': float(rep_data['avg_deal_value_30_days'].iloc[-1] if not rep_data.empty else 0),
        }
    
    @staticmethod
    def get_team_stats(df: pd.DataFrame) -> Dict:
        """Calculate team-wide statistics"""
        text_cols = ['mon_text', 'tue_text', 'wed_text', 'thur_text', 'fri_text', 'sat_text', 'sun_text']
        call_cols = ['mon_call', 'tue_call', 'wed_call', 'thur_call', 'fri_call', 'sat_call', 'sun_call']
        
        # Top performers
        revenue_by_rep = df.groupby('employee_id')['revenue_confirmed'].sum()
        leads_by_rep = df.groupby('employee_id')['lead_taken'].sum()
        
        # Calculate conversion rates by rep
        rep_stats = df.groupby('employee_id').agg({
            'lead_taken': 'sum',
            'tours_booked': 'sum',
            'employee_name': 'first'
        })
        rep_stats['conversion_rate'] = (rep_stats['tours_booked'] / rep_stats['lead_taken'] * 100).fillna(0)
        
        # Activity patterns
        daily_texts = df[text_cols].sum()
        daily_calls = df[call_cols].sum()
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        # Date range
        min_date = df['dated'].min().strftime('%Y-%m-%d')
        max_date = df['dated'].max().strftime('%Y-%m-%d')
        
        return {
            'total_employees': int(df['employee_id'].nunique()),
            'total_records': int(len(df)),
            'date_range': f"{min_date} to {max_date}",
            'total_leads': int(df['lead_taken'].sum()),
            'total_tours': int(df['tours_booked'].sum()),
            'total_applications': int(df['applications'].sum()),
            'total_revenue': float(df['revenue_confirmed'].sum()),
            'team_conversion_rate': float((df['tours_booked'].sum() / df['lead_taken'].sum() * 100) if df['lead_taken'].sum() > 0 else 0),
            'team_app_rate': float((df['applications'].sum() / df['tours_booked'].sum() * 100) if df['tours_booked'].sum() > 0 else 0),
            'avg_daily_leads': float(df['lead_taken'].mean()),
            'avg_daily_tours': float(df['tours_booked'].mean()),
            'avg_daily_apps': float(df['applications'].mean()),
            'avg_daily_revenue': float(df['revenue_confirmed'].mean()),
            'top_revenue_rep': str(df.loc[df.groupby('employee_id')['revenue_confirmed'].sum().idxmax(), 'employee_name']),
            'top_revenue': float(revenue_by_rep.max()),
            'top_leads_rep': str(df.loc[df.groupby('employee_id')['lead_taken'].sum().idxmax(), 'employee_name']),
            'top_leads': int(leads_by_rep.max()),
            'top_conversion_rep': str(rep_stats.loc[rep_stats['conversion_rate'].idxmax(), 'employee_name']),
            'top_conversion': float(rep_stats['conversion_rate'].max()),
            'total_texts': int(df[text_cols].sum().sum()),
            'total_calls': int(df[call_cols].sum().sum()),
            'most_active_text_day': days[daily_texts.argmax()],
            'most_active_call_day': days[daily_calls.argmax()],
        }
    
    @staticmethod
    def get_trends_stats(df: pd.DataFrame, time_period: str) -> Dict:
        """Calculate trends and forecasting data"""
        df_sorted = df.sort_values('dated')
        
        # Group by time period
        if time_period == "weekly":
            df_sorted['period'] = df_sorted['dated'].dt.to_period('W')
            period_info = "Weekly analysis"
        elif time_period == "monthly":
            df_sorted['period'] = df_sorted['dated'].dt.to_period('M')
            period_info = "Monthly analysis"
        else:  # quarterly
            df_sorted['period'] = df_sorted['dated'].dt.to_period('Q')
            period_info = "Quarterly analysis"
        
        # Aggregate by period
        trends = df_sorted.groupby('period').agg({
            'lead_taken': 'sum',
            'tours_booked': 'sum',
            'applications': 'sum',
            'revenue_confirmed': 'sum'
        }).reset_index()
        
        if len(trends) < 2:
            return {"error": "Insufficient data for trend analysis"}
        
        # Calculate trends
        leads_trend = "increasing" if trends['lead_taken'].iloc[-1] > trends['lead_taken'].iloc[0] else "decreasing"
        tours_trend = "increasing" if trends['tours_booked'].iloc[-1] > trends['tours_booked'].iloc[0] else "decreasing"
        apps_trend = "increasing" if trends['applications'].iloc[-1] > trends['applications'].iloc[0] else "decreasing"
        revenue_trend = "increasing" if trends['revenue_confirmed'].iloc[-1] > trends['revenue_confirmed'].iloc[0] else "decreasing"
        
        # Period-over-period growth
        latest_leads = trends['lead_taken'].iloc[-1]
        prev_leads = trends['lead_taken'].iloc[-2] if len(trends) > 1 else latest_leads
        lead_growth = ((latest_leads - prev_leads) / prev_leads * 100) if prev_leads > 0 else 0
        
        latest_revenue = trends['revenue_confirmed'].iloc[-1]
        prev_revenue = trends['revenue_confirmed'].iloc[-2] if len(trends) > 1 else latest_revenue
        revenue_growth = ((latest_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else 0
        
        # Conversion trends
        trends['conversion_rate'] = (trends['tours_booked'] / trends['lead_taken'] * 100).fillna(0)
        conversion_trend = "improving" if trends['conversion_rate'].iloc[-1] > trends['conversion_rate'].iloc[0] else "declining"
        
        # Best and worst periods
        best_revenue_period = trends.loc[trends['revenue_confirmed'].idxmax(), 'period']
        worst_revenue_period = trends.loc[trends['revenue_confirmed'].idxmin(), 'period']
        
        return {
            'period_info': period_info,
            'num_periods': int(len(trends)),
            'leads_trend': leads_trend,
            'tours_trend': tours_trend,
            'apps_trend': apps_trend,
            'revenue_trend': revenue_trend,
            'latest_leads': int(latest_leads),
            'latest_tours': int(trends['tours_booked'].iloc[-1]),
            'latest_apps': int(trends['applications'].iloc[-1]),
            'latest_revenue': float(latest_revenue),
            'period_lead_growth': float(lead_growth),
            'period_revenue_growth': float(revenue_growth),
            'conversion_trend': conversion_trend,
            'best_periods': str(best_revenue_period),
            'worst_periods': str(worst_revenue_period),
        }