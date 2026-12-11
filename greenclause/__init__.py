"""GreenClause: contract-bound verification of sustainability-linked bond covenants."""
from .checker import check, evaluate_spt, Verdict
from .headline import headline_verdict

__version__ = "0.1.0"
__all__ = ["check", "evaluate_spt", "Verdict", "headline_verdict", "__version__"]
