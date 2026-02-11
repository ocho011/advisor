from typing import Dict, List, Any
from dataclasses import dataclass


@dataclass
class CopyrightabilityResult:
    is_copyrightable: bool
    originality_score: float
    expression_score: float
    protectable_score: float
    details: Dict[str, Any]
    reasoning: str


@dataclass
class SubstantialSimilarityResult:
    likelihood: str
    technical_score: float
    access_likelihood: str
    idea_expression_score: float
    overall_factors: Dict[str, Any]
    verdict: str


class LegalJudgmentEngine:
    def __init__(self):
        self.idea_expression_indicators = [
            "general concept",
            "system",
            "method",
            "process",
            "idea",
            "principle",
        ]

        self.creative_indicators = [
            "unique",
            "original",
            "creative",
            "distinctive",
            "artistic",
            "literary",
        ]

    def evaluate_copyrightability(
        self, text: str, text_type: str = "general"
    ) -> CopyrightabilityResult:
        originality = self._evaluate_originality(text)
        expression = self._evaluate_expression(text)
        protectable = self._evaluate_protectable_subject(text)

        is_copyrightable = all(
            [
                originality["score"] >= 50,
                expression["score"] >= 50,
                protectable["score"] >= 50,
            ]
        )

        reasoning = self._generate_copyrightability_reasoning(
            originality, expression, protectable, is_copyrightable
        )

        return CopyrightabilityResult(
            is_copyrightable=is_copyrightable,
            originality_score=originality["score"],
            expression_score=expression["score"],
            protectable_score=protectable["score"],
            details={
                "originality": originality,
                "expression": expression,
                "protectable": protectable,
            },
            reasoning=reasoning,
        )

    def _evaluate_originality(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        creative_count = sum(
            1 for indicator in self.creative_indicators if indicator in text_lower
        )

        word_count = len(text.split())
        if word_count < 10:
            score = 30
        elif word_count < 50:
            score = 50 + min(creative_count * 5, 30)
        else:
            score = 70 + min(creative_count * 3, 25)

        return {
            "score": min(score, 100),
            "word_count": word_count,
            "creative_indicators_found": creative_count,
            "assessment": "high" if score >= 70 else "medium" if score >= 50 else "low",
        }

    def _evaluate_expression(self, text: str) -> Dict[str, Any]:
        has_structure = any(
            [
                "." in text and len(text.split(".")) > 1,
                "\n" in text,
                len(text.split()) > 20,
            ]
        )

        idea_count = sum(
            1
            for indicator in self.idea_expression_indicators
            if indicator in text.lower()
        )

        score = 80 if has_structure else 40
        score -= min(idea_count * 10, 30)

        return {
            "score": max(score, 0),
            "has_structure": has_structure,
            "idea_indicators": idea_count,
            "assessment": "expression"
            if score >= 60
            else "mixed"
            if score >= 40
            else "idea",
        }

    def _evaluate_protectable_subject(self, text: str) -> Dict[str, Any]:
        facts_indicators = ["fact", "data", "statistic", "date", "number", "list"]
        fact_count = sum(
            1 for indicator in facts_indicators if indicator in text.lower()
        )

        word_count = len(text.split())
        fact_ratio = fact_count / max(word_count / 10, 1)

        if fact_ratio > 0.5:
            score = 30
        elif fact_ratio > 0.3:
            score = 55
        else:
            score = 80

        return {
            "score": score,
            "fact_density": fact_ratio,
            "assessment": "protectable"
            if score >= 60
            else "limited"
            if score >= 40
            else "unprotectable",
        }

    def _generate_copyrightability_reasoning(
        self,
        originality: Dict,
        expression: Dict,
        protectable: Dict,
        is_copyrightable: bool,
    ) -> str:
        if is_copyrightable:
            return f"창작성({originality['score']:.0f}%), 표현성({expression['score']:.0f}%), 보호가능성({protectable['score']:.0f}%) 모두 충족. 저작물성 인정됨."
        else:
            failed = []
            if originality["score"] < 50:
                failed.append("창작성")
            if expression["score"] < 50:
                failed.append("표현성")
            if protectable["score"] < 50:
                failed.append("보호가능성")
            return f"{', '.join(failed)} 부족. 저작물성 불인정."

    def evaluate_substantial_similarity(
        self, technical_similarity: float, original_text: str, target_text: str
    ) -> SubstantialSimilarityResult:
        if technical_similarity >= 80:
            likelihood = "high"
        elif technical_similarity >= 50:
            likelihood = "medium"
        else:
            likelihood = "low"

        access = self._assess_accessibility(original_text, target_text)
        idea_expr = self._assess_idea_expression(original_text, target_text)

        verdict = self._generate_similarity_verdict(
            likelihood, access["likelihood"], idea_expr["score"]
        )

        return SubstantialSimilarityResult(
            likelihood=likelihood,
            technical_score=technical_similarity,
            access_likelihood=access["likelihood"],
            idea_expression_score=idea_expr["score"],
            overall_factors={"access": access, "idea_expression": idea_expr},
            verdict=verdict,
        )

    def _assess_accessibility(self, original: str, target: str) -> Dict[str, Any]:
        original_words = set(original.lower().split())
        target_words = set(target.lower().split())
        overlap = len(original_words & target_words)
        total = len(original_words | target_words)

        ratio = overlap / total if total > 0 else 0

        if ratio > 0.8:
            likelihood = "high"
        elif ratio > 0.5:
            likelihood = "medium"
        else:
            likelihood = "low"

        return {
            "likelihood": likelihood,
            "vocabulary_overlap": ratio,
            "shared_terms": overlap,
        }

    def _assess_idea_expression(self, original: str, target: str) -> Dict[str, Any]:
        original_ideas = sum(
            1
            for indicator in self.idea_expression_indicators
            if indicator in original.lower()
        )
        target_ideas = sum(
            1
            for indicator in self.idea_expression_indicators
            if indicator in target.lower()
        )

        score = 100 - min((original_ideas + target_ideas) * 10, 50)

        return {
            "score": score,
            "original_idea_indicators": original_ideas,
            "target_idea_indicators": target_ideas,
            "assessment": "expression"
            if score >= 70
            else "mixed"
            if score >= 50
            else "idea_heavy",
        }

    def _generate_similarity_verdict(
        self, likelihood: str, access: str, idea_score: float
    ) -> str:
        if likelihood == "high" and access in ["high", "medium"] and idea_score >= 60:
            return "실질적 유사성 높음. 침해 가능성 있음."
        elif likelihood == "medium" and idea_score >= 50:
            return "실질적 유사성 중간. 추가 검토 필요."
        else:
            return "실질적 유사성 낮음. 침해 가능성 낮음."
