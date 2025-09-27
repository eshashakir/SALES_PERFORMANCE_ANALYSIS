"""
LLM-based analysis and insights generation for sales performance data
"""

import logging
import os
from typing import Dict

import openai
from openai import AsyncOpenAI  

logger = logging.getLogger(__name__)

class LLMAnalyzer:
    """Handles LLM-based analysis of sales data"""
    
    @staticmethod
    async def get_completion(prompt: str, max_tokens: int = 500) -> str:
        """Get completion from OpenAI API"""
        try:
            client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            response = await client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a sales performance analyst with expertise in interpreting sales metrics and providing actionable insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error getting LLM completion: {e}")
            return f"Error analyzing data: {str(e)}"

    @staticmethod
    def format_individual_analysis_prompt(rep_data: Dict, rep_stats: Dict) -> str:
        """Format prompt for individual representative analysis"""
        return f"""
        Analyze the performance of sales representative {rep_data['name']} (ID: {rep_data['id']}).

        KEY PERFORMANCE METRICS:
        - Total Records: {rep_stats['total_records']} days
        - Average Daily Leads: {rep_stats['avg_leads']:.1f}
        - Average Daily Tours Booked: {rep_stats['avg_tours']:.1f}
        - Average Daily Applications: {rep_stats['avg_applications']:.1f}
        - Total Confirmed Revenue: ${rep_stats['total_revenue']:,.0f}
        - Average Tours per Lead: {rep_stats['avg_tours_per_lead']:.2f}
        - Average Apps per Tour: {rep_stats['avg_apps_per_tour']:.2f}
        - Average Close Rate: {rep_stats['avg_close_rate']:.1f}%

        ACTIVITY PATTERNS:
        - Most Active Text Day: {rep_stats['most_active_text_day']} ({rep_stats['max_texts']} texts)
        - Most Active Call Day: {rep_stats['most_active_call_day']} ({rep_stats['max_calls']} calls)
        - Daily Text Average: {rep_stats['avg_daily_texts']:.1f}
        - Daily Call Average: {rep_stats['avg_daily_calls']:.1f}

        RECENT PERFORMANCE (Last 30 Days):
        - Recent Close Rate: {rep_stats['recent_close_rate']:.1f}%
        - Recent Deal Value: ${rep_stats['recent_deal_value']:,.0f}

        Please provide:
        1. Performance assessment (excellent/good/needs improvement)
        2. Key strengths and areas for improvement
        3. Specific actionable recommendations
        4. Comparison to typical sales benchmarks
        5. Activity pattern insights

        Format your response as a brief, concise analysis (maximum 3-4 sentences per section).
        Use **bold headings** for each section (e.g., **Performance Assessment**, **Key Strengths**, etc.).
        Keep each section short and to the point.
        """

    @staticmethod
    def format_team_analysis_prompt(team_stats: Dict) -> str:
        """Format prompt for team analysis"""
        return f"""
        Analyze the overall sales team performance based on the following metrics:

        TEAM OVERVIEW:
        - Total Team Members: {team_stats['total_employees']}
        - Total Data Points: {team_stats['total_records']} employee-days
        - Date Range: {team_stats['date_range']}

        AGGREGATE PERFORMANCE:
        - Total Leads Taken: {team_stats['total_leads']:,.0f}
        - Total Tours Booked: {team_stats['total_tours']:,.0f}
        - Total Applications: {team_stats['total_applications']:,.0f}
        - Total Confirmed Revenue: ${team_stats['total_revenue']:,.0f}
        - Average Conversion Rate (Tours/Leads): {team_stats['team_conversion_rate']:.2f}%
        - Average Application Rate (Apps/Tours): {team_stats['team_app_rate']:.2f}%

        DAILY AVERAGES:
        - Average Daily Leads per Rep: {team_stats['avg_daily_leads']:.1f}
        - Average Daily Tours per Rep: {team_stats['avg_daily_tours']:.1f}
        - Average Daily Applications per Rep: {team_stats['avg_daily_apps']:.1f}
        - Average Daily Revenue per Rep: ${team_stats['avg_daily_revenue']:.0f}

        TOP PERFORMERS:
        - Highest Revenue Rep: {team_stats['top_revenue_rep']} (${team_stats['top_revenue']:,.0f})
        - Most Leads Rep: {team_stats['top_leads_rep']} ({team_stats['top_leads']} leads)
        - Best Conversion Rep: {team_stats['top_conversion_rep']} ({team_stats['top_conversion']:.1f}%)

        ACTIVITY INSIGHTS:
        - Total Team Texts: {team_stats['total_texts']:,.0f}
        - Total Team Calls: {team_stats['total_calls']:,.0f}
        - Most Active Text Day: {team_stats['most_active_text_day']}
        - Most Active Call Day: {team_stats['most_active_call_day']}

        Please provide:
        1. Overall team performance assessment
        2. Key team strengths and challenges
        3. Performance distribution insights
        4. Recommendations for team improvement
        5. Activity pattern analysis
        6. Revenue and conversion insights

        Format as a brief team performance summary (maximum 3-4 sentences per section).
        Use **bold headings** for each section (e.g., **Team Performance Assessment**, **Key Strengths**, etc.).
        Keep each section concise and actionable.
        """

    @staticmethod
    def format_trends_analysis_prompt(trends_data: Dict, time_period: str) -> str:
        """Format prompt for trends analysis"""
        return f"""
        Analyze sales performance trends and provide forecasting insights for {time_period} analysis:

        TREND DATA:
        - Analysis Period: {trends_data['period_info']}
        - Number of Periods: {trends_data['num_periods']}

        PERFORMANCE TRENDS:
        - Lead Generation Trend: {trends_data['leads_trend']}
        - Tours Trend: {trends_data['tours_trend']}
        - Applications Trend: {trends_data['apps_trend']}
        - Revenue Trend: {trends_data['revenue_trend']}

        RECENT PERFORMANCE:
        - Latest Period Leads: {trends_data['latest_leads']:,.0f}
        - Latest Period Tours: {trends_data['latest_tours']:,.0f}
        - Latest Period Apps: {trends_data['latest_apps']:,.0f}
        - Latest Period Revenue: ${trends_data['latest_revenue']:,.0f}

        COMPARATIVE ANALYSIS:
        - Period-over-Period Lead Growth: {trends_data['period_lead_growth']:.1f}%
        - Period-over-Period Revenue Growth: {trends_data['period_revenue_growth']:.1f}%
        - Conversion Rate Trend: {trends_data['conversion_trend']}

        SEASONAL PATTERNS:
        - Best Performing Periods: {trends_data['best_periods']}
        - Lowest Performing Periods: {trends_data['worst_periods']}

        Please provide:
        1. Trend analysis summary
        2. Performance trajectory assessment
        3. Seasonal pattern insights
        4. Short-term forecast (next 2-3 periods)
        5. Key trend drivers and factors
        6. Strategic recommendations based on trends
        7. Risk factors and opportunities

        Format as a brief trends and forecasting summary (maximum 3-4 sentences per section).
        Use **bold headings** for each section (e.g., **Trend Analysis**, **Performance Trajectory**, etc.).
        Keep each section concise and focused on key insights.
        """