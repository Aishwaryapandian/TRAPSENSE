
"""
BehaviorAnalyzer — analyzes captured interactions separately for each decoy.
"""

import logging
from typing import List, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attacker_behavior import AttackerBehaviorProfile
from app.models.decoy_interaction import DecoyInteraction
from app.services.analysis.classifier import classify_interactions

logger = logging.getLogger(__name__)


class BehaviorAnalyzer:
    """Creates one behavior profile per attacker IP and decoy."""

    async def get_distinct_ips(self, session: AsyncSession) -> List[str]:
        result = await session.execute(
            select(DecoyInteraction.source_ip).distinct()
        )
        return list(result.scalars().all())

    async def get_distinct_pairs(
        self, session: AsyncSession
    ) -> List[Tuple[str, str]]:
        result = await session.execute(
            select(
                DecoyInteraction.source_ip,
                DecoyInteraction.decoy_id,
            ).distinct()
        )
        return [(ip, decoy_id) for ip, decoy_id in result.all()]

    async def analyze_source_ip(
        self,
        source_ip: str,
        session: AsyncSession,
        decoy_id: str | None = None,
    ) -> AttackerBehaviorProfile:
        """Analyze one IP's interactions with one specific decoy."""

        if decoy_id is None:
            result = await session.execute(
                select(DecoyInteraction.decoy_id)
                .where(DecoyInteraction.source_ip == source_ip)
                .distinct()
            )
            decoy_ids = list(result.scalars().all())

            if len(decoy_ids) != 1:
                raise ValueError(
                    "A decoy_id is required when an IP has interactions "
                    "with multiple decoys."
                )

            decoy_id = decoy_ids[0]

        result = await session.execute(
            select(DecoyInteraction)
            .where(
                DecoyInteraction.source_ip == source_ip,
                DecoyInteraction.decoy_id == decoy_id,
            )
            .order_by(DecoyInteraction.timestamp)
        )
        rows = result.scalars().all()

        if not rows:
            raise ValueError(
                f"No interactions found for {source_ip} on {decoy_id}."
            )

        interaction_dicts = [
            {
                "requested_path": row.requested_path,
                "http_method": row.http_method,
                "query_params": row.query_params,
                "timestamp": row.timestamp,
            }
            for row in rows
        ]

        result_cls = classify_interactions(source_ip, interaction_dicts)

        existing_result = await session.execute(
            select(AttackerBehaviorProfile).where(
                AttackerBehaviorProfile.source_ip == source_ip,
                AttackerBehaviorProfile.decoy_id == decoy_id,
            )
        )
        profile = existing_result.scalar_one_or_none()

        if profile is None:
            profile = AttackerBehaviorProfile(
                source_ip=source_ip,
                decoy_id=decoy_id,
            )
            session.add(profile)

        profile.first_seen = result_cls.first_seen
        profile.last_seen = result_cls.last_seen
        profile.total_requests = result_cls.total_requests
        profile.unique_paths = result_cls.unique_paths
        profile.duration_seconds = result_cls.duration_seconds
        profile.request_frequency_per_min = (
            result_cls.request_frequency_per_min
        )
        profile.sensitive_path_attempts = (
            result_cls.sensitive_path_attempts
        )
        profile.repetition_ratio = result_cls.repetition_ratio
        profile.classified_categories = result_cls.classified_categories
        profile.classification_details = result_cls.classification_details

        await session.flush()
        await session.refresh(profile)
        return profile

    async def analyze_all(self, session: AsyncSession) -> dict:
        """Analyze every distinct attacker-IP and decoy combination."""

        pairs = await self.get_distinct_pairs(session)
        created = 0
        updated = 0

        for source_ip, decoy_id in pairs:
            existing_result = await session.execute(
                select(AttackerBehaviorProfile.id).where(
                    AttackerBehaviorProfile.source_ip == source_ip,
                    AttackerBehaviorProfile.decoy_id == decoy_id,
                )
            )
            existed = existing_result.scalar_one_or_none() is not None

            await self.analyze_source_ip(
                source_ip, session, decoy_id=decoy_id
            )

            if existed:
                updated += 1
            else:
                created += 1

        await session.commit()

        return {
            "source_ips_processed": len({ip for ip, _ in pairs}),
            "profiles_created": created,
            "profiles_updated": updated,
        }


behavior_analyzer = BehaviorAnalyzer()
