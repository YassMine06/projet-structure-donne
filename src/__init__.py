"""Package principal du moteur algorithmique de compression de Huffman."""

from .node import Node
from .frequency import FrequencyAnalyzer

__all__ = ["Node", "FrequencyAnalyzer"]
