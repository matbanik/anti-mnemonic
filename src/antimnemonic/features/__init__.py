from __future__ import annotations

from antimnemonic.config import AppConfig
from antimnemonic.features.character_frequency import CharacterFrequencyFeature
from antimnemonic.features.digit_position import DigitPositionFeature
from antimnemonic.features.kenlm_score import KenlmRarityFeature
from antimnemonic.features.keyboard import KeyboardFeature
from antimnemonic.features.ngrams import NgramRarityFeature
from antimnemonic.features.patterns import PatternAbsenceFeature
from antimnemonic.features.pronounceability import PronounceabilityFeature
from antimnemonic.features.visual import VisualFeature
from antimnemonic.tables import load_character_frequencies, load_chunks, load_ngram_frequencies
from antimnemonic.types import Feature


def build_features(config: AppConfig) -> tuple[Feature, ...]:
    frequencies = load_character_frequencies(config.character_frequency_path)
    ngrams = load_ngram_frequencies(config.ngram_frequency_path)
    chunks = load_chunks(config.chunks_path)
    return (
        CharacterFrequencyFeature(config, frequencies),
        NgramRarityFeature(config, ngrams),
        KenlmRarityFeature(config),
        PronounceabilityFeature(config),
        PatternAbsenceFeature(config, chunks),
        KeyboardFeature(config),
        DigitPositionFeature(config),
        VisualFeature(config),
    )
