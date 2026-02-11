from typing import Dict, List, Any
from datetime import datetime


class ReportGenerator:
    def __init__(self):
        self.template = """
# 저작권 침해 분석 레포트

## 1. 사건 개요

### 1.1 분석 정보
- 분석 ID: {analysis_id}
- 분석 일시: {analysis_date}
- 사건 제목: {case_title}

### 1.2 원저작물 정보
| 항목 | 내용 |
|------|------|
| 제목 | {original_title} |
| 유형 | {original_type} |
| 길이 | {original_length} 자 |

### 1.3 침해 의심물 정보
| 항목 | 내용 |
|------|------|
| 제목 | {target_title} |
| 유형 | {target_type} |
| 길이 | {target_length} 자 |

---

## 2. 저작물성 검토

### 2.1 종합 판단
- **저작물성**: {copyrightability_status}
- **창작성 점수**: {originality_score:.0f}/100
- **표현성 점수**: {expression_score:.0f}/100
- **보호가능성 점수**: {protectable_score:.0f}/100

### 2.2 판단 근거
{copyrightability_reasoning}

---

## 3. 실질적 유사성 분석

### 3.1 종합 유사도
**{similarity_overall:.1f}%**

### 3.2 알고리즘별 분석 결과
| 알고리즘 | 유사도 | 비고 |
|----------|--------|------|
| Levenshtein | {similarity_levenshtein:.1f}% | 문자열 편집 거리 |
| Cosine | {similarity_cosine:.1f}% | TF-IDF 기반 |
| Jaccard | {similarity_jaccard:.1f}% | 집합 기반 |
| Sequence | {similarity_sequence:.1f}% | 순서 비교 |

### 3.3 유사 구간 상세
{similar_sections}

---

## 4. 법적 판단

### 4.1 침해 가능성 평가
- **종합 판단**: {legal_verdict}
- **유사성 수준**: {similarity_likelihood}
- **접촉 가능성**: {access_likelihood}

### 4.2 판단 근거
{legal_reasoning}

---

## 5. 결론 및 권고사항

### 5.1 결론
{conclusion}

### 5.2 권고사항
1. 전문 변호사/변리사와 상담하시기 바랍니다.
2. 본 분석은 기술적 유사성 분석 결과이며, 최종 법적 판단은 법원이나 전문가의 검토가 필요합니다.
3. 관련 증거 자료를 충분히 확보하시기 바랍니다.

---

**면책 조항**: 본 분석은 기술적 유사성 분석 결과를 바탕으로 한 참고 자료입니다. 최종적인 법적 판단은 법원이나 전문가의 검토가 필요합니다.

**분석 시스템**: IP Infringement Analyzer v1.0
**생성 일시**: {report_date}
"""

    def generate(
        self,
        analysis_id: str,
        case_data: Dict[str, Any],
        text_analysis: Dict[str, Any],
        legal_analysis: Dict[str, Any],
    ) -> str:
        similar_sections = self._format_similar_sections(
            text_analysis.get("matches", [])
        )

        copyrightability = legal_analysis.get("copyrightability", {})
        similarity = legal_analysis.get("similarity", {})

        report = self.template.format(
            analysis_id=analysis_id,
            analysis_date=case_data.get("analysis_date", datetime.now().isoformat()),
            case_title=case_data.get("title", "미지정"),
            original_title=case_data.get("original_title", "원저작물"),
            original_type=case_data.get("original_type", "텍스트"),
            original_length=text_analysis.get("original_length", 0),
            target_title=case_data.get("target_title", "침해의심물"),
            target_type=case_data.get("target_type", "텍스트"),
            target_length=text_analysis.get("target_length", 0),
            copyrightability_status="인정"
            if copyrightability.get("is_copyrightable")
            else "불인정",
            originality_score=copyrightability.get("originality_score", 0),
            expression_score=copyrightability.get("expression_score", 0),
            protectable_score=copyrightability.get("protectable_score", 0),
            copyrightability_reasoning=copyrightability.get("reasoning", ""),
            similarity_overall=text_analysis.get("similarity", 0),
            similarity_levenshtein=text_analysis.get("algorithm_results", {}).get(
                "levenshtein", 0
            ),
            similarity_cosine=text_analysis.get("algorithm_results", {}).get(
                "cosine", 0
            ),
            similarity_jaccard=text_analysis.get("algorithm_results", {}).get(
                "jaccard", 0
            ),
            similarity_sequence=text_analysis.get("algorithm_results", {}).get(
                "sequence", 0
            ),
            similar_sections=similar_sections,
            legal_verdict=similarity.get("verdict", "판단 불가"),
            similarity_likelihood=self._translate_likelihood(
                similarity.get("likelihood", "low")
            ),
            access_likelihood=self._translate_likelihood(
                similarity.get("access_likelihood", "low")
            ),
            legal_reasoning=self._generate_legal_reasoning(legal_analysis),
            conclusion=self._generate_conclusion(legal_analysis, text_analysis),
            report_date=datetime.now().isoformat(),
        )

        return report

    def _format_similar_sections(self, matches: List[Dict[str, Any]]) -> str:
        if not matches:
            return "유사 구간이 발견되지 않았습니다."

        sections = []
        for i, match in enumerate(matches[:5], 1):
            section = f"""
#### 유사 구간 {i}
- **유형**: {self._translate_match_type(match.get("match_type", "suspected"))}
- **유사도**: {match.get("similarity", 0):.1f}%
- **원본**: {match.get("original_text", "")[:100]}...
- **대상**: {match.get("target_text", "")[:100]}...
"""
            sections.append(section)

        return "\n".join(sections)

    def _translate_likelihood(self, likelihood: str) -> str:
        mapping = {"high": "높음", "medium": "중간", "low": "낮음"}
        return mapping.get(likelihood, likelihood)

    def _translate_match_type(self, match_type: str) -> str:
        mapping = {
            "identical": "동일",
            "similar": "유사",
            "paraphrased": "의역",
            "suspected": "의심",
        }
        return mapping.get(match_type, match_type)

    def _generate_legal_reasoning(self, legal_analysis: Dict[str, Any]) -> str:
        similarity = legal_analysis.get("similarity", {})
        factors = similarity.get("overall_factors", {})

        reasoning_parts = []

        access = factors.get("access", {})
        if access:
            reasoning_parts.append(
                f"접촉 가능성: {self._translate_likelihood(access.get('likelihood', 'low'))} "
                f"(어휘 중첩률 {access.get('vocabulary_overlap', 0):.1%})"
            )

        idea_expr = factors.get("idea_expression", {})
        if idea_expr:
            reasoning_parts.append(
                f"아이디어-표현 이분법: {idea_expr.get('assessment', 'unknown')} "
                f"(표현성 점수 {idea_expr.get('score', 0):.0f}%)"
            )

        return (
            "\n\n".join(reasoning_parts) if reasoning_parts else "상세 분석 데이터 없음"
        )

    def _generate_conclusion(
        self, legal_analysis: Dict[str, Any], text_analysis: Dict[str, Any]
    ) -> str:
        copyrightability = legal_analysis.get("copyrightability", {})
        similarity = legal_analysis.get("similarity", {})

        if not copyrightability.get("is_copyrightable"):
            return (
                "원저작물의 저작물성이 인정되지 않아 침해 판단의 대상이 되지 않습니다."
            )

        likelihood = similarity.get("likelihood", "low")
        if likelihood == "high":
            return (
                "원저작물과 침해 의심물 간에 실질적 유사성이 높게 나타납니다. "
                "접촉 가능성을 고려할 때, 저작권 침해가 의심됩니다. "
                "법적 검토를 위해 전문가 상담을 권장합니다."
            )
        elif likelihood == "medium":
            return (
                "일부 유사성이 확인되었으나, 실질적 유사성 판단을 위해서는 "
                "추가적인 법적 검토가 필요합니다."
            )
        else:
            return (
                "원저작물과 침해 의심물 간의 유사성이 낮아 "
                "저작권 침해 가능성은 낮은 것으로 판단됩니다."
            )
