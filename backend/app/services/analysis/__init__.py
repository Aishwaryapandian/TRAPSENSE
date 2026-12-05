"""Attacker Behavior Analysis Subsystem.

Provides rule-based behavioral classification and profiling of interactions
captured by TRAPSENSE decoy services. Groups interactions by source IP,
applies transparent classification rules, computes session metrics,
and persists attacker behavior profiles.

Components:
- classifier: Rule-based classification engine with documented category rules.
- analyzer:   Session grouping by source IP, metric calculation, and DB persistence.
"""

from app.services.analysis.analyzer import BehaviorAnalyzer, behavior_analyzer
from app.services.analysis.classifier import classify_interactions, ClassificationResult

__all__ = [
    "BehaviorAnalyzer",
    "behavior_analyzer",
    "classify_interactions",
    "ClassificationResult",
]
