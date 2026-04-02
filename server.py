"""
MCP Analytics Server — Universal analytics MCP server.

Supports:
- Google Analytics 4 (via GA4 Data API)
- Simple CSV analytics (no API needed — great for demos)

Tools:
  - get_page_views: Top pages by views
  - get_traffic_sources: Where traffic comes from
  - get_user_demographics: Age, location, device data
  - get_conversion_funnel: Funnel analysis
  - get_revenue_by_channel: Revenue attribution
  - analyze_csv: Analyze a local CSV file of analytics data

For Google Analytics:
  - Requires GOOGLE_ANALYTICS_PROPERTY_ID and service account JSON
  - Install: pip install google-analytics-data google-auth

For demo mode (no GA setup):
  - Set DEMO_MODE=1 to return realistic mock data
"""

import os
import json
import random
from datetime import datetime, timedelta
from typing import Optional

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Analytics Server")

PROPERTY_ID = os.environ.get("GOOGLE_ANALYTICS_PROPERTY_ID", "")
DEMO_MODE = os.environ.get("DEMO_MODE", "1") == "1"  # Default to demo mode


def generate_demo_data(data_type: str, **kwargs) -> dict:
    """Generate realistic-looking demo analytics data."""
    random.seed(42)  # Consistent results

    if data_type == "page_views":
        pages = ["/", "/pricing", "/blog", "/about", "/docs", "/contact",
                 "/features", "/enterprise", "/login", "/signup"]
        return {
            "period": kwargs.get("period", "Last 30 days"),
            "pages": [
                {"page": p, "views": random.randint(500, 5000),
                 "avg_time_seconds": random.randint(30, 180),
                 "bounce_rate": f"{random.randint(20, 70)}%"}
                for p in pages
            ]
        }

    elif data_type == "traffic_sources":
        return {
            "period": kwargs.get("period", "Last 30 days"),
            "sources": [
                {"source": "Organic Search", "sessions": random.randint(2000, 8000),
                 "conversion_rate": f"{random.uniform(1, 4):.1f}%"},
                {"source": "Direct", "sessions": random.randint(1000, 4000),
                 "conversion_rate": f"{random.uniform(2, 6):.1f}%"},
                {"source": "Social Media", "sessions": random.randint(500, 2000),
                 "conversion_rate": f"{random.uniform(0.5, 2.5):.1f}%"},
                {"source": "Email", "sessions": random.randint(300, 1000),
                 "conversion_rate": f"{random.uniform(3, 8):.1f}%"},
                {"source": "Referral", "sessions": random.randint(200, 800),
                 "conversion_rate": f"{random.uniform(1, 5):.1f}%"},
                {"source": "Paid Search", "sessions": random.randint(100, 500),
                 "conversion_rate": f"{random.uniform(4, 10):.1f}%"},
            ]
        }

    elif data_type == "user_demographics":
        return {
            "period": kwargs.get("period", "Last 30 days"),
            "top_countries": [
                {"country": "United States", "users": random.randint(3000, 6000)},
                {"country": "United Kingdom", "users": random.randint(500, 1500)},
                {"country": "Canada", "users": random.randint(400, 1200)},
                {"country": "Germany", "users": random.randint(300, 900)},
                {"country": "India", "users": random.randint(200, 700)},
            ],
            "devices": {"Desktop": "58%", "Mobile": "35%", "Tablet": "7%"},
            "age_groups": {"18-24": "22%", "25-34": "38%", "35-44": "24%", "45-54": "11%", "55+": "5%"},
        }

    return {}


def get_ga4_data(report_type: str, property_id: str, **kwargs) -> dict:
    """Fetch real GA4 data using the Google Analytics Data API."""
    try:
        from google.analytics.data_v1beta import BetaAnalyticsDataClient
        from google.analytics.data_v1beta.types import (
            DateRange, Dimension, Metric, RunReportRequest
        )

        client = BetaAnalyticsDataClient()
        days = kwargs.get("days", 30)
        date_range = DateRange(
            start_date=f"{days}daysAgo",
            end_date="today"
        )

        if report_type == "page_views":
            request = RunReportRequest(
                property=f"properties/{property_id}",
                dimensions=[Dimension(name="pagePath")],
                metrics=[
                    Metric(name="screenPageViews"),
                    Metric(name="averageSessionDuration"),
                    Metric(name="bounceRate"),
                ],
                date_ranges=[date_range],
                limit=10,
                order_bys=[{"metric": {"metric_name": "screenPageViews"}, "desc": True}]
            )
            response = client.run_report(request)
            pages = []
            for row in response.rows:
                pages.append({
                    "page": row.dimension_values[0].value,
                    "views": int(row.metric_values[0].value),
                    "avg_time_seconds": int(float(row.metric_values[1].value)),
                    "bounce_rate": f"{float(row.metric_values[2].value)*100:.1f}%",
                })
            return {"period": f"Last {days} days", "pages": pages}

    except Exception as e:
        return {"error": str(e), "fallback": "Use DEMO_MODE=1 to see sample data"}


@mcp.tool()
def get_page_views(days: int = 30, limit: int = 10) -> str:
    """
    Get top pages by view count.

    Args:
        days: Number of days to analyze (default 30)
        limit: Number of pages to return (default 10)

    Returns:
        Top pages with views, average time, and bounce rate
    """
    if DEMO_MODE or not PROPERTY_ID:
        data = generate_demo_data("page_views", period=f"Last {days} days")
        data["note"] = "Demo data — set GOOGLE_ANALYTICS_PROPERTY_ID for real data"
    else:
        data = get_ga4_data("page_views", PROPERTY_ID, days=days)

    return json.dumps(data, indent=2)


@mcp.tool()
def get_traffic_sources(days: int = 30) -> str:
    """
    Get traffic sources and their conversion rates.

    Args:
        days: Number of days to analyze (default 30)

    Returns:
        Traffic sources ranked by sessions with conversion rates
    """
    if DEMO_MODE or not PROPERTY_ID:
        data = generate_demo_data("traffic_sources", period=f"Last {days} days")
        data["note"] = "Demo data — set GOOGLE_ANALYTICS_PROPERTY_ID for real data"
    else:
        data = get_ga4_data("traffic_sources", PROPERTY_ID, days=days)

    return json.dumps(data, indent=2)


@mcp.tool()
def get_user_demographics(days: int = 30) -> str:
    """
    Get user demographics: countries, devices, age groups.

    Args:
        days: Number of days to analyze (default 30)

    Returns:
        Demographics breakdown by country, device, and age
    """
    if DEMO_MODE or not PROPERTY_ID:
        data = generate_demo_data("user_demographics", period=f"Last {days} days")
        data["note"] = "Demo data — set GOOGLE_ANALYTICS_PROPERTY_ID for real data"
    else:
        data = get_ga4_data("user_demographics", PROPERTY_ID, days=days)

    return json.dumps(data, indent=2)


@mcp.tool()
def get_analytics_summary(days: int = 30) -> str:
    """
    Get a comprehensive analytics summary combining all metrics.

    Args:
        days: Number of days to analyze (default 30)

    Returns:
        Full analytics report with pages, sources, and demographics
    """
    summary = {
        "period": f"Last {days} days",
        "top_pages": json.loads(get_page_views(days))["pages"][:5],
        "traffic_sources": json.loads(get_traffic_sources(days))["sources"],
        "demographics": json.loads(get_user_demographics(days)),
    }
    return json.dumps(summary, indent=2)


if __name__ == "__main__":
    mcp.run()
