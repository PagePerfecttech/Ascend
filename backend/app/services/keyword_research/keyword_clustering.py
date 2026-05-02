"""Keyword clustering engine."""
import logging
from typing import List, Dict, Any, Set
from collections import defaultdict

logger = logging.getLogger(__name__)


class KeywordClusteringEngine:
    """Engine for clustering related keywords."""

    def __init__(self):
        """Initialize the clustering engine."""
        pass

    def cluster_by_semantic_similarity(
        self, keywords: List[str], similarity_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Cluster keywords by semantic similarity.

        Args:
            keywords: List of keywords to cluster
            similarity_threshold: Minimum similarity score for clustering

        Returns:
            List of keyword clusters
        """
        if not keywords:
            return []

        clusters = []
        used_keywords: Set[str] = set()

        for keyword in keywords:
            if keyword.lower() in used_keywords:
                continue

            # Start a new cluster
            cluster = {
                "primary_keyword": keyword,
                "keywords": [keyword],
                "cluster_id": f"cluster_{len(clusters)}",
            }
            used_keywords.add(keyword.lower())

            # Find similar keywords
            for other_keyword in keywords:
                if other_keyword.lower() in used_keywords:
                    continue

                similarity = self._calculate_semantic_similarity(keyword, other_keyword)
                if similarity >= similarity_threshold:
                    cluster["keywords"].append(other_keyword)
                    used_keywords.add(other_keyword.lower())

            clusters.append(cluster)

        return clusters

    def cluster_by_search_volume(
        self, keywords: List[Dict[str, Any]], volume_range: int = 1000
    ) -> List[Dict[str, Any]]:
        """Cluster keywords by search volume ranges.

        Args:
            keywords: List of keyword dictionaries with search_volume
            volume_range: Range for each volume cluster

        Returns:
            List of keyword clusters grouped by volume
        """
        if not keywords:
            return []

        # Sort by search volume
        sorted_keywords = sorted(
            keywords, key=lambda x: x.get("search_volume", 0), reverse=True
        )

        clusters = []
        current_cluster = None
        current_volume = None

        for keyword in sorted_keywords:
            volume = keyword.get("search_volume", 0)

            # Determine cluster based on volume range
            if current_volume is None:
                cluster_key = (volume // volume_range) * volume_range
            else:
                cluster_key = (volume // volume_range) * volume_range

            if current_cluster is None or cluster_key != current_volume:
                if current_cluster:
                    clusters.append(current_cluster)

                current_volume = cluster_key
                current_cluster = {
                    "cluster_id": f"volume_{cluster_key}",
                    "volume_range": f"{cluster_key}-{cluster_key + volume_range}",
                    "keywords": [keyword],
                }
            else:
                current_cluster["keywords"].append(keyword)

        if current_cluster:
            clusters.append(current_cluster)

        return clusters

    def cluster_by_search_intent(
        self, keywords: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Cluster keywords by search intent.

        Args:
            keywords: List of keyword dictionaries

        Returns:
            List of keyword clusters grouped by intent
        """
        intent_clusters = defaultdict(list)

        for keyword in keywords:
            intent = keyword.get("search_intent", "informational")
            intent_clusters[intent].append(keyword)

        clusters = []
        for intent, kws in intent_clusters.items():
            clusters.append(
                {
                    "cluster_id": f"intent_{intent}",
                    "search_intent": intent,
                    "keywords": kws,
                    "cluster_size": len(kws),
                }
            )

        return clusters

    def _calculate_semantic_similarity(self, keyword1: str, keyword2: str) -> float:
        """Calculate semantic similarity between two keywords.

        Args:
            keyword1: First keyword
            keyword2: Second keyword

        Returns:
            Similarity score (0-1)
        """
        words1 = set(keyword1.lower().split())
        words2 = set(keyword2.lower().split())

        if not words1 or not words2:
            return 0.0

        # Jaccard similarity
        intersection = len(words1 & words2)
        union = len(words1 | words2)

        if union == 0:
            return 0.0

        return intersection / union

    def merge_clusters(
        self, clusters: List[Dict[str, Any]], merge_threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """Merge similar clusters.

        Args:
            clusters: List of clusters to merge
            merge_threshold: Minimum similarity for merging

        Returns:
            List of merged clusters
        """
        if len(clusters) <= 1:
            return clusters

        merged = []
        used_indices: Set[int] = set()

        for i, cluster1 in enumerate(clusters):
            if i in used_indices:
                continue

            merged_cluster = cluster1.copy()
            merged_cluster["keywords"] = cluster1.get("keywords", []).copy()

            for j, cluster2 in enumerate(clusters[i + 1 :], start=i + 1):
                if j in used_indices:
                    continue

                similarity = self._calculate_cluster_similarity(cluster1, cluster2)
                if similarity >= merge_threshold:
                    # Merge cluster2 into merged_cluster
                    merged_cluster["keywords"].extend(cluster2.get("keywords", []))
                    used_indices.add(j)

            merged.append(merged_cluster)

        return merged

    def _calculate_cluster_similarity(
        self, cluster1: Dict[str, Any], cluster2: Dict[str, Any]
    ) -> float:
        """Calculate similarity between two clusters.

        Args:
            cluster1: First cluster
            cluster2: Second cluster

        Returns:
            Similarity score (0-1)
        """
        keywords1 = cluster1.get("keywords", [])
        keywords2 = cluster2.get("keywords", [])

        if not keywords1 or not keywords2:
            return 0.0

        # Calculate average similarity between keywords
        similarities = []
        for kw1 in keywords1[:3]:  # Sample first 3 keywords
            for kw2 in keywords2[:3]:
                kw1_str = (
                    kw1.get("keyword", kw1)
                    if isinstance(kw1, dict)
                    else kw1
                )
                kw2_str = (
                    kw2.get("keyword", kw2)
                    if isinstance(kw2, dict)
                    else kw2
                )
                similarity = self._calculate_semantic_similarity(kw1_str, kw2_str)
                similarities.append(similarity)

        return sum(similarities) / len(similarities) if similarities else 0.0

    def create_topic_map(
        self, clusters: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Create a topic map from clusters.

        Args:
            clusters: List of clusters

        Returns:
            Topic map structure
        """
        topic_map = {
            "total_clusters": len(clusters),
            "clusters": [],
            "relationships": [],
        }

        for i, cluster in enumerate(clusters):
            keywords = cluster.get("keywords", [])
            keyword_strs = [
                k.get("keyword", k) if isinstance(k, dict) else k
                for k in keywords
            ]

            topic_map["clusters"].append(
                {
                    "cluster_id": cluster.get("cluster_id", f"cluster_{i}"),
                    "primary_keyword": cluster.get("primary_keyword", keyword_strs[0] if keyword_strs else ""),
                    "keywords": keyword_strs,
                    "size": len(keywords),
                }
            )

        # Find relationships between clusters
        for i, cluster1 in enumerate(topic_map["clusters"]):
            for j, cluster2 in enumerate(topic_map["clusters"][i + 1 :], start=i + 1):
                similarity = self._calculate_cluster_similarity(
                    clusters[i], clusters[j]
                )
                if similarity > 0.3:
                    topic_map["relationships"].append(
                        {
                            "cluster1": cluster1["cluster_id"],
                            "cluster2": cluster2["cluster_id"],
                            "similarity": similarity,
                        }
                    )

        return topic_map
