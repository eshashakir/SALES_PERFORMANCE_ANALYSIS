"""
API routes and endpoints for sales performance analysis system
"""

import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd
from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from data_analyzer import DataAnalyzer
from data_manager import SalesData, TimePeriod
from llm_analyzer import LLMAnalyzer

logger = logging.getLogger(__name__)

# Create API router
router = APIRouter()

# Global data store
sales_data = None

def get_sales_data():
    """Get the current sales data, raise exception if not loaded"""
    global sales_data
    if sales_data is None:
        raise HTTPException(
            status_code=503, 
            detail="Sales data not loaded. Please check server configuration."
        )
    return sales_data


@router.get("/api/rep_performance")
async def get_rep_performance(
    rep_id: int = Query(..., description="Sales representative ID", ge=1)
):
    """Get detailed performance analysis for a specific sales representative"""
    
    data = get_sales_data()
    
    try:
        # Validate representative exists
        rep_info = data.df[data.df['employee_id'] == rep_id]
        if rep_info.empty:
            available_reps = data.df['employee_id'].unique()[:5]  # Show first 5
            raise HTTPException(
                status_code=404, 
                detail=f"Representative with ID {rep_id} not found. Available IDs: {available_reps.tolist()}"
            )
        
        rep_name = rep_info['employee_name'].iloc[0]
        
        # Calculate statistics
        rep_stats = DataAnalyzer.get_individual_stats(data.df, rep_id)
        
        # Check if OpenAI API key is configured
        if not os.getenv("OPENAI_API_KEY"):
            logger.warning("OpenAI API key not configured, skipping LLM analysis")
            analysis = "LLM analysis unavailable: OpenAI API key not configured"
        else:
            # Generate LLM analysis
            prompt = LLMAnalyzer.format_individual_analysis_prompt(
                {'id': rep_id, 'name': rep_name}, rep_stats
            )
            analysis = await LLMAnalyzer.get_completion(prompt)
        
        return {
            "representative_id": rep_id,
            "representative_name": rep_name,
            "performance_metrics": rep_stats,
            "ai_analysis": analysis,
            "generated_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Data validation error: {str(e)}")
    except Exception as e:
        logger.error(f"Error in rep_performance: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/api/team_performance")
async def get_team_performance():
    """Get overall sales team performance summary"""
    
    data = get_sales_data()
    
    try:
        # Calculate team statistics
        team_stats = DataAnalyzer.get_team_stats(data.df)
        
        # Check if OpenAI API key is configured
        if not os.getenv("OPENAI_API_KEY"):
            logger.warning("OpenAI API key not configured, skipping LLM analysis")
            analysis = "LLM analysis unavailable: OpenAI API key not configured"
        else:
            # Generate LLM analysis
            prompt = LLMAnalyzer.format_team_analysis_prompt(team_stats)
            analysis = await LLMAnalyzer.get_completion(prompt, max_tokens=600)
        
        return {
            "team_metrics": team_stats,
            "ai_analysis": analysis,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in team_performance: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/api/performance_trends")
async def get_performance_trends(
    time_period: TimePeriod = Query(TimePeriod.monthly, description="Time period for trend analysis")
):
    """Analyze sales performance trends and provide forecasting insights"""
    
    data = get_sales_data()
    
    try:
        # Calculate trends
        trends_stats = DataAnalyzer.get_trends_stats(data.df, time_period.value)
        
        if "error" in trends_stats:
            raise HTTPException(status_code=400, detail=trends_stats["error"])
        
        # Check if OpenAI API key is configured
        if not os.getenv("OPENAI_API_KEY"):
            logger.warning("OpenAI API key not configured, skipping LLM analysis")
            analysis = "LLM analysis unavailable: OpenAI API key not configured"
        else:
            # Generate LLM analysis
            prompt = LLMAnalyzer.format_trends_analysis_prompt(trends_stats, time_period.value)
            analysis = await LLMAnalyzer.get_completion(prompt, max_tokens=600)
        
        return {
            "time_period": time_period.value,
            "trends_metrics": trends_stats,
            "ai_analysis": analysis,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in performance_trends: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/api/representatives")
async def get_representatives():
    """Get list of all sales representatives"""
    
    data = get_sales_data()
    
    try:
        reps = data.df.groupby('employee_id')['employee_name'].first().reset_index()
        return {
            "representatives": [
                {"id": row['employee_id'], "name": row['employee_name']}
                for _, row in reps.iterrows()
            ],
            "total_count": len(reps)
        }
    except Exception as e:
        logger.error(f"Error getting representatives: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/api/upload_data")
async def upload_sales_data(file: UploadFile = File(...)):
    """Upload and replace sales data"""
    global sales_data
    
    try:
        # Validate file format
        if not file.filename.lower().endswith(('.csv', '.json')):
            raise HTTPException(
                status_code=400, 
                detail="Unsupported file format. Please upload a CSV or JSON file."
            )
        
        # Read file content
        content = await file.read()
        
        # Save temporary file
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as f:
            f.write(content)
        
        try:
            # Load new data
            new_sales_data = SalesData.auto_load(temp_path)
            
            # Validate required columns
            required_columns = ['employee_id', 'employee_name', 'created', 'dated', 'lead_taken', 'tours_booked', 'applications', 'revenue_confirmed']
            missing_columns = [col for col in required_columns if col not in new_sales_data.df.columns]
            
            if missing_columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required columns: {', '.join(missing_columns)}"
                )
            
            # Replace global data
            sales_data = new_sales_data
            
            logger.info(f"Successfully uploaded new data: {len(sales_data.df)} records, {sales_data.df['employee_id'].nunique()} employees")
            
            return {
                "message": "Data uploaded successfully",
                "records_count": len(sales_data.df),
                "employees_count": sales_data.df['employee_id'].nunique(),
                "date_range": {
                    "start": sales_data.df['dated'].min().strftime('%Y-%m-%d'),
                    "end": sales_data.df['dated'].max().strftime('%Y-%m-%d')
                },
                "uploaded_at": datetime.now().isoformat()
            }
            
        finally:
            # Clean up temporary file
            if Path(temp_path).exists():
                Path(temp_path).unlink()
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading data: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "data_loaded": sales_data is not None,
        "timestamp": datetime.now().isoformat()
    }

def set_sales_data(data: SalesData):
    """Set the global sales data"""
    global sales_data
    sales_data = data