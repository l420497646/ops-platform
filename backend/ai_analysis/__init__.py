"""
AI Analysis Package for Alert Processing and Correlation.

This package provides AI-powered analysis capabilities for alerts including:
- Alert classification
- Alert correlation and grouping
- Alert summarization
- Root cause analysis
"""

__version__ = "1.0.0"

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .engine import (
        AIAnalysisEngine,
        AnalysisResult,
        CorrelationResult,
        SummaryResult,
        RootCauseResult,
    )
    from .classifiers import (
        AlertClassifier,
        ClassificationResult,
    )
    from .correlation import (
        AlertCorrelator,
        CorrelationGroup,
    )
    from .summarizer import (
        AlertSummarizer,
        SummaryResult as SummarizerSummaryResult,
    )
    from .analyzers import (
        RootCauseAnalyzer,
        RootCauseResult as AnalyzerRootCauseResult,
        ImpactAssessment,
    )
else:
    # Runtime imports
    try:
        from .engine import (
            AIAnalysisEngine,
            AnalysisResult,
            CorrelationResult,
            SummaryResult,
            RootCauseResult,
        )
    except ImportError:
        AIAnalysisEngine = None
        AnalysisResult = None
        CorrelationResult = None
        SummaryResult = None
        RootCauseResult = None

    try:
        from .classifiers import (
            AlertClassifier,
            ClassificationResult,
        )
    except ImportError:
        AlertClassifier = None
        ClassificationResult = None

    try:
        from .correlation import (
            AlertCorrelator,
            CorrelationGroup,
        )
    except ImportError:
        AlertCorrelator = None
        CorrelationGroup = None

    try:
        from .summarizer import (
            AlertSummarizer,
        )
    except ImportError:
        AlertSummarizer = None

    try:
        from .analyzers import (
            RootCauseAnalyzer,
            ImpactAssessment,
        )
    except ImportError:
        RootCauseAnalyzer = None
        ImpactAssessment = None

# Exports
__all__ = [
    "__version__",
    # Engine
    "AIAnalysisEngine",
    "AnalysisResult",
    "CorrelationResult",
    "SummaryResult",
    "RootCauseResult",
    # Classifiers
    "AlertClassifier",
    "ClassificationResult",
    # Correlation
    "AlertCorrelator",
    "CorrelationGroup",
    # Summarizer
    "AlertSummarizer",
    # Analyzers
    "RootCauseAnalyzer",
    "ImpactAssessment",
]
