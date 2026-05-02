"""Google APIs router."""
import logging
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional

from app.services.google_service import GoogleService
from app.services.google_apis.base_client import GoogleAPIError
from app.schemas.google_apis import (
    SearchAnalyticsRequest,
    SearchAnalyticsResponse,
    RankingDataRequest,
    RankingDataResponse,
    TrafficMetricsRequest,
    TrafficMetricsResponse,
    OrganicTrafficRequest,
    OrganicTrafficResponse,
    ConversionDataRequest,
    ConversionDataResponse,
    CampaignDataRequest,
    CampaignDataResponse,
    KeywordDataRequest,
    KeywordDataResponse,
    APIErrorResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/google", tags=["google-apis"])

# Global service instance
_google_service: Optional[GoogleService] = None


def get_google_service() -> GoogleService:
    """Get or create the Google service instance."""
    global _google_service
    if _google_service is None:
        _google_service = GoogleService()
    return _google_service


# Search Console Endpoints


@router.post(
    "/search-console/analytics",
    response_model=SearchAnalyticsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Search Analytics",
    description="Retrieve search analytics data from Google Search Console",
    responses={
        400: {"model": APIErrorResponse, "description": "Bad request"},
        401: {"model": APIErrorResponse, "description": "Unauthorized"},
        500: {"model": APIErrorResponse, "description": "Internal server error"},
    },
)
async def get_search_analytics(
    request: SearchAnalyticsRequest,
    service: GoogleService = Depends(get_google_service),
):
    """Get search analytics data from Google Search Console.

    Returns impressions, clicks, CTR, and average position for keywords.
    """
    try:
        result = service.get_search_analytics(
            site_url=request.site_url,
            start_date=request.start_date,
            end_date=request.end_date,
        )
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post(
    "/search-console/rankings",
    response_model=RankingDataResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Ranking Data",
    description="Retrieve ranking data (keywords and positions) from Google Search Console",
)
async def get_ranking_data(
    request: RankingDataRequest,
    service: GoogleService = Depends(get_google_service),
):
    """Get ranking data from Google Search Console.

    Returns keywords with their current rankings and performance metrics.
    """
    try:
        result = service.get_ranking_data(
            site_url=request.site_url,
            start_date=request.start_date,
            end_date=request.end_date,
        )
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.get(
    "/search-console/crawl-statistics",
    status_code=status.HTTP_200_OK,
    summary="Get Crawl Statistics",
    description="Retrieve crawl statistics from Google Search Console",
)
async def get_crawl_statistics(
    site_url: Optional[str] = None,
    service: GoogleService = Depends(get_google_service),
):
    """Get crawl statistics from Google Search Console.

    Returns crawl rate and error information.
    """
    try:
        result = service.get_crawl_statistics(site_url=site_url)
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


# Analytics Endpoints


@router.post(
    "/analytics/traffic-metrics",
    response_model=TrafficMetricsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Traffic Metrics",
    description="Retrieve traffic metrics from Google Analytics 4",
)
async def get_traffic_metrics(
    request: TrafficMetricsRequest,
    service: GoogleService = Depends(get_google_service),
):
    """Get traffic metrics from Google Analytics 4.

    Returns active users, sessions, page views, and other traffic metrics.
    """
    try:
        result = service.get_traffic_metrics(
            property_id=request.property_id,
            start_date=request.start_date,
            end_date=request.end_date,
        )
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post(
    "/analytics/organic-traffic",
    response_model=OrganicTrafficResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Organic Traffic",
    description="Retrieve organic traffic data from Google Analytics 4",
)
async def get_organic_traffic(
    request: OrganicTrafficRequest,
    service: GoogleService = Depends(get_google_service),
):
    """Get organic traffic from Google Analytics 4.

    Returns traffic from organic search sources.
    """
    try:
        result = service.get_organic_traffic(
            property_id=request.property_id,
            start_date=request.start_date,
            end_date=request.end_date,
        )
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post(
    "/analytics/conversions",
    response_model=ConversionDataResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Conversion Data",
    description="Retrieve conversion data from Google Analytics 4",
)
async def get_conversion_data(
    request: ConversionDataRequest,
    service: GoogleService = Depends(get_google_service),
):
    """Get conversion data from Google Analytics 4.

    Returns conversion events and values.
    """
    try:
        result = service.get_conversion_data(
            property_id=request.property_id,
            start_date=request.start_date,
            end_date=request.end_date,
        )
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


# Google Ads Endpoints


@router.post(
    "/ads/campaigns",
    response_model=CampaignDataResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Campaign Data",
    description="Retrieve campaign performance data from Google Ads",
)
async def get_campaign_data(
    request: CampaignDataRequest,
    service: GoogleService = Depends(get_google_service),
):
    """Get campaign data from Google Ads.

    Returns campaign performance metrics including impressions, clicks, cost, and conversions.
    """
    try:
        result = service.get_campaign_data(
            customer_id=request.customer_id,
            start_date=request.start_date,
            end_date=request.end_date,
        )
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@router.post(
    "/ads/keywords",
    response_model=KeywordDataResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Keyword Data",
    description="Retrieve keyword performance data from Google Ads",
)
async def get_keyword_data(
    request: KeywordDataRequest,
    service: GoogleService = Depends(get_google_service),
):
    """Get keyword data from Google Ads.

    Returns keyword performance metrics including impressions, clicks, cost, and conversions.
    """
    try:
        result = service.get_keyword_data(
            customer_id=request.customer_id,
            start_date=request.start_date,
            end_date=request.end_date,
        )
        return result
    except GoogleAPIError as e:
        logger.error(f"Google API error: {str(e)}")
        raise HTTPException(
            status_code=e.status_code or status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


# Cache Management Endpoints


@router.delete(
    "/cache",
    status_code=status.HTTP_200_OK,
    summary="Clear Cache",
    description="Clear cached API responses",
)
async def clear_cache(
    api_type: Optional[str] = None,
    service: GoogleService = Depends(get_google_service),
):
    """Clear cached API responses.

    Args:
        api_type: API type to clear (search_console, analytics, ads) or None for all

    Returns:
        Number of cache keys deleted
    """
    try:
        deleted = service.clear_cache(api_type=api_type)
        return {
            "message": "Cache cleared successfully",
            "deleted_keys": deleted,
        }
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear cache",
        )
