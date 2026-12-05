"""
BehaviorAnalyzer — orchestrates behavior analysis of captured decoy interactions.

Reads only real DecoyInteraction records from the database.
Groups by source_ip, calls the classifier, and upserts AttackerBehaviorProfile rows.
"""

import logging
from dataclasses import asdict
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attacker_behavior import AttackerBehaviorProfile
from app.models.decoy_interaction import DecoyInteraction
from app.services.analysis.classifier import classify_interactions

logger = logging.getLogger(__name__)


class BehaviorAnalyzer:
    """Analyzes real decoy interaction telemetry and stores attacker behavior profiles."""

    async def get_distinct_ips(self, session: AsyncSession) -> List[str]:
        """Return all source IPs that have at least one captured interaction."""
        result = await session.execute(
            select(DecoyInteraction.source_ip).distinct()
        )
        return list(result.scalars().all())

    async def analyze_source_ip(
        self, source_ip: str, session: AsyncSession
    ) -> AttackerBehaviorProfile:
        """
        Analyze all interactions for a given source IP, classify behavior,
        and upsert an AttackerBehaviorProfile record.

        Parameters
        ----------
        source_ip : str
            The source IP address to analyze.
        session : AsyncSession
            An active SQLAlchemy async session.

        Returns
        -------
        AttackerBehaviorProfile
            The created or updated profile record.
        """
        # Fetch all real interactions for this IP from the database
        result = await session.execute(
            select(DecoyInteraction)
            .where(DecoyInteraction.source_ip == source_ip)
            .order_by(DecoyInteraction.timestamp)
        )
        rows = result.scalars().all()

        # Convert ORM rows to plain dicts for the classifier
        interaction_dicts = [
            {
                "requested_path": row.requested_path,
                "http_method": row.http_method,
                "query_params": row.query_params,
                "timestamp": row.timestamp,
            }
            for row in rows
        ]

        # Run classification
        result_cls = classify_interactions(source_ip, interaction_dicts)

        # Upsert AttackerBehaviorProfile (UPDATE if exists, INSERT if new)
        existing_result = await session.execute(
            select(AttackerBehaviorProfile)
            .where(AttackerBehaviorProfile.source_ip == source_ip)
        )
        profile = existing_result.scalar_one_or_none()

        if profile is None:
            profile = AttackerBehaviorProfile(source_ip=source_ip)
            session.add(profile)

        profile.first_seen = result_cls.first_seen
        profile.last_seen = result_cls.last_seen
        profile.total_requests = result_cls.total_requests
        profile.unique_paths = result_cls.unique_paths
        profile.duration_seconds = result_cls.duration_seconds
        profile.request_frequency_per_min = result_cls.request_frequency_per_min
        profile.sensitive_path_attempts = result_cls.sensitive_path_attempts
        profile.repetition_ratio = result_cls.repetition_ratio
        profile.classified_categories = result_cls.classified_categories
        profile.classification_details = result_cls.classification_details

        await session.flush()
        await session.refresh(profile)
        return profile

    async def analyze_all(self, session: AsyncSession) -> dict:
        """
        Analyze all distinct source IPs that have captured interactions.

        Returns a summary dict with counts of profiles created, updated,
        and total source IPs processed.
        """
        ips = await self.get_distinct_ips(session)

        created = 0
        updated = 0

        for ip in ips:
            # Check if profile already exists before analysis to track create vs update
            existing_result = await session.execute(
                select(AttackerBehaviorProfile).where(
                    AttackerBehaviorProfile.source_ip == ip
                )
            )
            existed = existing_result.scalar_one_or_none() is not None

            await self.analyze_source_ip(ip, session)

            if existed:
                updated += 1
            else:
                created += 1

        await session.commit()
        logger.info(
            "analyze_all completed: %d IPs processed, %d profiles created, %d updated",
            len(ips),
            created,
            updated,
        )
        return {
            "source_ips_processed": len(ips),
            "profiles_created": created,
            "profiles_updated": updated,
        }


# Module-level singleton
behavior_analyzer = BehaviorAnalyzer()
