from __future__ import annotations

# kenlm-ex has no type stubs.
# pyright: reportUnknownMemberType=false, reportMissingImports=false, reportUnknownVariableType=false, reportUnknownArgumentType=false, reportAttributeAccessIssue=false
from pathlib import Path

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.normalize import normalize_unit
from antimnemonic.paths import resolve_repo_path
from antimnemonic.types import FeatureValue


class KenlmRarityFeature(ConfiguredFeature):
    """Character-token KenLM log-probability mapped to rarity in [0, 1].

    Query bindings: `kenlm-ex` (`import kenlm`, LGPL-2.1-or-later).
    Model load failures are reported via is_available() rather than raised here.
    """

    name = "linguistic_rarity"

    def __init__(self, config: AppConfig) -> None:
        super().__init__(bounds_for(config, self.name))
        self._log_lo = config.kenlm_log10_lo
        self._log_hi = config.kenlm_log10_hi
        self._model_path = config.kenlm_model_path.strip()
        self._model: object | None = None
        self.unavailable_reason = ""
        if not self._model_path:
            self.unavailable_reason = "no kenlm.model_path"
            return
        try:
            import kenlm
        except ImportError:
            self.unavailable_reason = "kenlm package not installed"
            return
        path = resolve_repo_path(self._model_path)
        if not Path(path).is_file():
            self.unavailable_reason = f"model file missing: {path}"
            return
        try:
            self._model = kenlm.Model(str(path))
        except Exception as exc:  # kenlm raises RuntimeError/OSError on bad ARPA
            self.unavailable_reason = f"kenlm.Model failed: {exc}"
            self._model = None

    def is_available(self) -> bool:
        return self._model is not None

    def score(self, candidate: str) -> FeatureValue:
        if self._model is None:
            return self.bound(0.0, self.unavailable_reason)
        tokens = " ".join(candidate.upper())
        score_fn = self._model.score
        log10 = float(score_fn(tokens, bos=True, eos=True))
        rarity = 1.0 - normalize_unit(log10, self._log_lo, self._log_hi)
        return self.bound(rarity, f"log10={log10:.4f}")
