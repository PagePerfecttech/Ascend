"""Keyword trend analysis engine."""
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class KeywordTrendAnalyzer:
    """Analyzer for keyword trends."""

    def __init__(self):
        """Initialize the trend analyzer."""
        pass

    def analyze_trend(
        self, keyword: str, historical_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze trend for a keyword.

        Args:
            keyword: Keyword to analyze
            historical_data: List of historical data points with date and search_volume

        Returns:
            Trend analysis result
        """
        if not historical_data or len(historical_data) < 2:
            return {
                "keyword": keyword,
                "trend_direction": "insufficient_data",
                "trend_percentage": 0.0,
            }

        # Sort by date
        sorted_data = sorted(
            historical_data, key=lambda x: x.get("date", "")
        )

        # Get first and last values
        first_volume = sorted_data[0].get("search_volume", 0)
        last_volume = sorted_data[-1].get("search_volume", 0)

        # Calculate trend
        if first_volume == 0:
            trend_percentage = 0.0
        else:
            trend_percentage = ((last_volume - first_volume) / first_volume) * 100

        # Determine trend direction
        if trend_percentage > 5:
            trend_direction = "rising"
        elif trend_percentage < -5:
            trend_direction = "declining"
        else:
            trend_direction = "stable"

        # Calculate volatility
        volumes = [d.get("search_volume", 0) for d in sorted_data]
        avg_volume = sum(volumes) / len(volumes) if volumes else 0
        variance = sum((v - avg_volume) ** 2 for v in volumes) / len(volumes) if volumes else 0
        volatility = (variance ** 0.5) / avg_volume if avg_volume > 0 else 0

        return {
            "keyword": keyword,
            "trend_direction": trend_direction,
            "trend_percentage": trend_percentage,
            "volatility": volatility,
            "first_volume": first_volume,
            "last_volume": last_volume,
            "average_volume": avg_volume,
            "min_volume": min(volumes) if volumes else 0,
            "max_volume": max(volumes) if volumes else 0,
            "data_points": len(sorted_data),
        }

    def identify_emerging_keywords(
        self, keywords: List[Dict[str, Any]], growth_threshold: float = 20.0
    ) -> List[Dict[str, Any]]:
        """Identify emerging keywords with high growth.

        Args:
            keywords: List of keyword dictionaries with trend data
            growth_threshold: Minimum growth percentage to consider emerging

        Returns:
            List of emerging keywords
        """
        emerging = []

        for keyword in keywords:
            trend_percentage = keyword.get("trend_percentage", 0)
            trend_direction = keyword.get("trend_direction", "stable")

            if trend_direction == "rising" and trend_percentage >= growth_threshold:
                emerging.append(keyword)

        # Sort by growth percentage
        emerging.sort(key=lambda x: x.get("trend_percentage", 0), reverse=True)

        return emerging

    def identify_declining_keywords(
        self, keywords: List[Dict[str, Any]], decline_threshold: float = -20.0
    ) -> List[Dict[str, Any]]:
        """Identify declining keywords.

        Args:
            keywords: List of keyword dictionaries with trend data
            decline_threshold: Maximum decline percentage to consider declining

        Returns:
            List of declining keywords
        """
        declining = []

        for keyword in keywords:
            trend_percentage = keyword.get("trend_percentage", 0)
            trend_direction = keyword.get("trend_direction", "stable")

            if trend_direction == "declining" and trend_percentage <= decline_threshold:
                declining.append(keyword)

        # Sort by decline percentage
        declining.sort(key=lambda x: x.get("trend_percentage", 0))

        return declining

    def forecast_keyword_volume(
        self, keyword: str, historical_data: List[Dict[str, Any]], periods: int = 3
    ) -> List[Dict[str, Any]]:
        """Forecast future search volume for a keyword.

        Args:
            keyword: Keyword to forecast
            historical_data: List of historical data points
            periods: Number of periods to forecast

        Returns:
            List of forecasted data points
        """
        if not historical_data or len(historical_data) < 2:
            return []

        # Sort by date
        sorted_data = sorted(
            historical_data, key=lambda x: x.get("date", "")
        )

        # Get volumes
        volumes = [d.get("search_volume", 0) for d in sorted_data]

        # Simple linear regression forecast
        n = len(volumes)
        x_values = list(range(n))
        y_values = volumes

        # Calculate slope and intercept
        x_mean = sum(x_values) / n
        y_mean = sum(y_values) / n

        numerator = sum((x_values[i] - x_mean) * (y_values[i] - y_mean) for i in range(n))
        denominator = sum((x_values[i] - x_mean) ** 2 for i in range(n))

        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator

        intercept = y_mean - slope * x_mean

        # Generate forecasts
        forecasts = []
        last_date = datetime.fromisoformat(sorted_data[-1].get("date", datetime.now().isoformat()))

        for i in range(1, periods + 1):
            forecast_date = last_date + timedelta(days=30 * i)
            forecast_volume = max(0, int(intercept + slope * (n + i - 1)))

            forecasts.append({
                "date": forecast_date.isoformat(),
                "forecasted_volume": forecast_volume,
                "confidence": 0.7 if i <= 2 else 0.5,
            })

        return forecasts

    def analyze_seasonality(
        self, keyword: str, historical_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze seasonality patterns for a keyword.

        Args:
            keyword: Keyword to analyze
            historical_data: List of historical data points with date and search_volume

        Returns:
            Seasonality analysis
        """
        if not historical_data or len(historical_data) < 12:
            return {
                "keyword": keyword,
                "has_seasonality": False,
                "reason": "insufficient_data",
            }

        # Group by month
        monthly_data = {}
        for data_point in historical_data:
            date_str = data_point.get("date", "")
            try:
                date = datetime.fromisoformat(date_str)
                month = date.month
                if month not in monthly_data:
                    monthly_data[month] = []
                monthly_data[month].append(data_point.get("search_volume", 0))
            except ValueError:
                continue

        if len(monthly_data) < 12:
            return {
                "keyword": keyword,
                "has_seasonality": False,
                "reason": "insufficient_months",
            }

        # Calculate average volume per month
        monthly_averages = {
            month: sum(volumes) / len(volumes)
            for month, volumes in monthly_data.items()
        }

        # Calculate overall average
        overall_average = sum(monthly_averages.values()) / len(monthly_averages)

        # Calculate seasonality index
        seasonality_indices = {
            month: (avg / overall_average) * 100
            for month, avg in monthly_averages.items()
        }

        # Determine if there's significant seasonality
        max_index = max(seasonality_indices.values())
        min_index = min(seasonality_indices.values())
        seasonality_range = max_index - min_index

        has_seasonality = seasonality_range > 20  # More than 20% variation

        # Identify peak and low months
        peak_month = max(seasonality_indices, key=seasonality_indices.get)
        low_month = min(seasonality_indices, key=seasonality_indices.get)

        return {
            "keyword": keyword,
            "has_seasonality": has_seasonality,
            "seasonality_range": seasonality_range,
            "monthly_indices": seasonality_indices,
            "peak_month": peak_month,
            "low_month": low_month,
            "peak_index": seasonality_indices[peak_month],
            "low_index": seasonality_indices[low_month],
        }

    def get_trend_summary(
        self, keywords: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Get summary of trends across multiple keywords.

        Args:
            keywords: List of keyword dictionaries with trend data

        Returns:
            Trend summary
        """
        if not keywords:
            return {}

        rising = sum(1 for k in keywords if k.get("trend_direction") == "rising")
        declining = sum(1 for k in keywords if k.get("trend_direction") == "declining")
        stable = sum(1 for k in keywords if k.get("trend_direction") == "stable")

        avg_trend = sum(k.get("trend_percentage", 0) for k in keywords) / len(keywords)

        return {
            "total_keywords": len(keywords),
            "rising_keywords": rising,
            "declining_keywords": declining,
            "stable_keywords": stable,
            "rising_percentage": (rising / len(keywords)) * 100,
            "declining_percentage": (declining / len(keywords)) * 100,
            "stable_percentage": (stable / len(keywords)) * 100,
            "average_trend_percentage": avg_trend,
        }
