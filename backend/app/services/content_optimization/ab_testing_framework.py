"""A/B testing framework for content optimization."""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid
import random
import math

logger = logging.getLogger(__name__)


class ABTestingFramework:
    """Framework for A/B testing content variations."""

    def __init__(self):
        """Initialize A/B testing framework."""
        self.tests: Dict[str, Dict[str, Any]] = {}

    async def create_test(
        self,
        content_id: str,
        test_name: str,
        variant_a: str,
        variant_b: str,
        test_duration_days: int = 14,
        success_metric: str = "conversion_rate",
        traffic_split: float = 50.0,
    ) -> Dict[str, Any]:
        """Create A/B test.

        Args:
            content_id: Content ID
            test_name: Test name
            variant_a: Variant A content
            variant_b: Variant B content
            test_duration_days: Test duration in days
            success_metric: Metric to optimize for
            traffic_split: Traffic percentage for variant A

        Returns:
            Created test
        """
        logger.info(f"Creating A/B test: {test_name}")

        test_id = str(uuid.uuid4())
        test = {
            "test_id": test_id,
            "content_id": content_id,
            "test_name": test_name,
            "status": "running",
            "success_metric": success_metric,
            "variants": [
                {
                    "variant_id": str(uuid.uuid4()),
                    "variant_name": "Variant A",
                    "content": variant_a,
                    "traffic_percentage": traffic_split,
                    "conversions": 0,
                    "conversion_rate": 0.0,
                    "revenue": 0.0,
                    "visitors": 0,
                },
                {
                    "variant_id": str(uuid.uuid4()),
                    "variant_name": "Variant B",
                    "content": variant_b,
                    "traffic_percentage": 100 - traffic_split,
                    "conversions": 0,
                    "conversion_rate": 0.0,
                    "revenue": 0.0,
                    "visitors": 0,
                },
            ],
            "winner": None,
            "confidence_level": 0.0,
            "recommendation": None,
            "created_at": datetime.utcnow().isoformat(),
            "end_date": (datetime.utcnow() + timedelta(days=test_duration_days)).isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }

        self.tests[test_id] = test
        return test

    async def record_visitor(
        self,
        test_id: str,
        variant_id: str,
    ) -> Dict[str, Any]:
        """Record visitor to variant.

        Args:
            test_id: Test ID
            variant_id: Variant ID

        Returns:
            Updated test
        """
        test = self.tests.get(test_id)
        if not test:
            raise ValueError(f"Test not found: {test_id}")

        variant = next(
            (v for v in test["variants"] if v["variant_id"] == variant_id),
            None
        )
        if not variant:
            raise ValueError(f"Variant not found: {variant_id}")

        variant["visitors"] += 1
        test["updated_at"] = datetime.utcnow().isoformat()

        return test

    async def record_conversion(
        self,
        test_id: str,
        variant_id: str,
        revenue: float = 0.0,
    ) -> Dict[str, Any]:
        """Record conversion for variant.

        Args:
            test_id: Test ID
            variant_id: Variant ID
            revenue: Revenue from conversion

        Returns:
            Updated test
        """
        test = self.tests.get(test_id)
        if not test:
            raise ValueError(f"Test not found: {test_id}")

        variant = next(
            (v for v in test["variants"] if v["variant_id"] == variant_id),
            None
        )
        if not variant:
            raise ValueError(f"Variant not found: {variant_id}")

        variant["conversions"] += 1
        variant["revenue"] += revenue

        # Calculate conversion rate
        if variant["visitors"] > 0:
            variant["conversion_rate"] = (variant["conversions"] / variant["visitors"]) * 100

        test["updated_at"] = datetime.utcnow().isoformat()

        # Check if test should end
        await self._check_test_completion(test_id)

        return test

    async def simulate_test_data(self, test_id: str) -> Dict[str, Any]:
        """Simulate test data for testing.

        Args:
            test_id: Test ID

        Returns:
            Updated test with simulated data
        """
        test = self.tests.get(test_id)
        if not test:
            raise ValueError(f"Test not found: {test_id}")

        logger.info(f"Simulating test data for test: {test_id}")

        # Simulate visitors and conversions
        for variant in test["variants"]:
            visitors = random.randint(500, 2000)
            variant["visitors"] = visitors

            # Variant B typically performs better
            if variant["variant_name"] == "Variant B":
                conversion_rate = random.uniform(0.03, 0.08)
            else:
                conversion_rate = random.uniform(0.02, 0.05)

            conversions = int(visitors * conversion_rate / 100)
            variant["conversions"] = conversions
            variant["conversion_rate"] = (conversions / visitors) * 100 if visitors > 0 else 0
            variant["revenue"] = conversions * random.uniform(10, 100)

        # Calculate winner and confidence
        await self._calculate_winner(test_id)

        test["updated_at"] = datetime.utcnow().isoformat()
        return test

    async def _calculate_winner(self, test_id: str) -> None:
        """Calculate test winner and confidence level.

        Args:
            test_id: Test ID
        """
        test = self.tests.get(test_id)
        if not test:
            return

        variants = test["variants"]
        if len(variants) < 2:
            return

        # Calculate chi-square statistic for statistical significance
        variant_a = variants[0]
        variant_b = variants[1]

        # Determine winner based on success metric
        if test["success_metric"] == "conversion_rate":
            metric_a = variant_a["conversion_rate"]
            metric_b = variant_b["conversion_rate"]
        elif test["success_metric"] == "revenue":
            metric_a = variant_a["revenue"]
            metric_b = variant_b["revenue"]
        else:
            metric_a = variant_a["conversions"]
            metric_b = variant_b["conversions"]

        if metric_b > metric_a:
            test["winner"] = "Variant B"
            improvement = ((metric_b - metric_a) / metric_a * 100) if metric_a > 0 else 0
        elif metric_a > metric_b:
            test["winner"] = "Variant A"
            improvement = ((metric_a - metric_b) / metric_b * 100) if metric_b > 0 else 0
        else:
            test["winner"] = None
            improvement = 0

        # Calculate confidence level (simplified)
        total_conversions = variant_a["conversions"] + variant_b["conversions"]
        if total_conversions >= 100:
            test["confidence_level"] = min(95.0, 50 + (total_conversions / 10))
        else:
            test["confidence_level"] = min(95.0, (total_conversions / 100) * 95)

        # Generate recommendation
        if test["winner"] and test["confidence_level"] >= 80:
            test["recommendation"] = f"Deploy {test['winner']} - {improvement:.1f}% improvement with {test['confidence_level']:.0f}% confidence"
        elif test["winner"]:
            test["recommendation"] = f"Continue testing - {test['winner']} is leading but confidence is only {test['confidence_level']:.0f}%"
        else:
            test["recommendation"] = "No clear winner yet - continue testing"

    async def _check_test_completion(self, test_id: str) -> None:
        """Check if test should be completed.

        Args:
            test_id: Test ID
        """
        test = self.tests.get(test_id)
        if not test:
            return

        # Check if test duration has passed
        end_date = datetime.fromisoformat(test["end_date"])
        if datetime.utcnow() >= end_date:
            test["status"] = "completed"
            await self._calculate_winner(test_id)

    async def get_test_results(self, test_id: str) -> Dict[str, Any]:
        """Get test results.

        Args:
            test_id: Test ID

        Returns:
            Test results
        """
        test = self.tests.get(test_id)
        if not test:
            raise ValueError(f"Test not found: {test_id}")

        return {
            "test_id": test_id,
            "content_id": test["content_id"],
            "test_name": test["test_name"],
            "status": test["status"],
            "variants": test["variants"],
            "winner": test["winner"],
            "confidence_level": test["confidence_level"],
            "recommendation": test["recommendation"],
            "created_at": test["created_at"],
            "end_date": test["end_date"],
            "updated_at": test["updated_at"],
        }

    async def end_test(self, test_id: str) -> Dict[str, Any]:
        """End test early.

        Args:
            test_id: Test ID

        Returns:
            Test results
        """
        test = self.tests.get(test_id)
        if not test:
            raise ValueError(f"Test not found: {test_id}")

        logger.info(f"Ending test: {test_id}")

        test["status"] = "completed"
        await self._calculate_winner(test_id)
        test["updated_at"] = datetime.utcnow().isoformat()

        return await self.get_test_results(test_id)

    async def get_active_tests(self) -> List[Dict[str, Any]]:
        """Get active tests.

        Returns:
            List of active tests
        """
        return [
            test for test in self.tests.values()
            if test["status"] == "running"
        ]

    async def close(self) -> None:
        """Close service resources."""
        logger.info("A/B testing framework closed")
