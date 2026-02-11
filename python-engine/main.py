#!/usr/bin/env python3
import sys
import json
import logging
from typing import Dict, Any

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def handle_command(command: str, data: Dict[str, Any]) -> Dict[str, Any]:
    if command == "ping":
        return {"success": True, "message": "pong"}
    elif command == "analyze-text":
        return handle_text_analysis(data)
    elif command == "analyze-image":
        return handle_image_analysis(data)
    elif command == "analyze-code":
        return handle_code_analysis(data)
    else:
        return {"success": False, "error": f"Unknown command: {command}"}


def handle_text_analysis(data: Dict[str, Any]) -> Dict[str, Any]:
    try:
        from core.text_analyzer import TextAnalyzer
        from core.legal_engine import LegalJudgmentEngine
        from core.report_generator import ReportGenerator

        original = data.get("original", "")
        target = data.get("target", "")

        if not original or not target:
            return {"success": False, "error": "Missing text data"}

        text_analyzer = TextAnalyzer()
        legal_engine = LegalJudgmentEngine()
        report_gen = ReportGenerator()

        text_result = text_analyzer.analyze(original, target)

        if not text_result.success:
            return {"success": False, "error": text_result.error}

        copyrightability = legal_engine.evaluate_copyrightability(original)
        similarity = legal_engine.evaluate_substantial_similarity(
            text_result.similarity, original, target
        )

        legal_analysis = {
            "copyrightability": {
                "is_copyrightable": copyrightability.is_copyrightable,
                "originality_score": copyrightability.originality_score,
                "expression_score": copyrightability.expression_score,
                "protectable_score": copyrightability.protectable_score,
                "reasoning": copyrightability.reasoning,
            },
            "similarity": {
                "likelihood": similarity.likelihood,
                "technical_score": similarity.technical_score,
                "access_likelihood": similarity.access_likelihood,
                "idea_expression_score": similarity.idea_expression_score,
                "overall_factors": similarity.overall_factors,
                "verdict": similarity.verdict,
            },
        }

        case_data = {
            "title": data.get("caseTitle", "분석 사건"),
            "original_title": data.get("originalTitle", "원저작물"),
            "original_type": "텍스트",
            "target_title": data.get("targetTitle", "침해의심물"),
            "target_type": "텍스트",
        }

        text_analysis_dict = {
            "similarity": text_result.similarity,
            "algorithm_results": text_result.algorithm_results,
            "matches": text_result.matches,
            "original_length": text_result.original_length,
            "target_length": text_result.target_length,
        }

        report = report_gen.generate(
            data.get("analysisId", "unknown"),
            case_data,
            text_analysis_dict,
            legal_analysis,
        )

        return {
            "success": True,
            "similarity": text_result.similarity,
            "algorithm_results": text_result.algorithm_results,
            "matches": text_result.matches,
            "original_length": text_result.original_length,
            "target_length": text_result.target_length,
            "legal_analysis": legal_analysis,
            "report": report,
        }
    except Exception as e:
        logger.error(f"Text analysis error: {e}")
        return {"success": False, "error": str(e)}


def handle_image_analysis(data: Dict[str, Any]) -> Dict[str, Any]:
    try:
        from core.image_analyzer import ImageAnalyzer

        original_path = data.get("originalPath", "")
        target_path = data.get("targetPath", "")

        if not original_path or not target_path:
            return {"success": False, "error": "Missing image paths"}

        analyzer = ImageAnalyzer()
        result = analyzer.analyze(original_path, target_path)

        return {
            "success": result.success,
            "similarity": result.similarity,
            "algorithm_results": result.algorithm_results,
            "original_size": result.original_size,
            "target_size": result.target_size,
            "error": result.error,
        }
    except Exception as e:
        logger.error(f"Image analysis error: {e}")
        return {"success": False, "error": str(e)}


def handle_code_analysis(data: Dict[str, Any]) -> Dict[str, Any]:
    try:
        from core.code_analyzer import CodeAnalyzer

        original = data.get("original", "")
        target = data.get("target", "")
        language = data.get("language", "python")

        if not original or not target:
            return {"success": False, "error": "Missing code data"}

        analyzer = CodeAnalyzer(language=language)
        result = analyzer.analyze(original, target)

        return result
    except Exception as e:
        logger.error(f"Code analysis error: {e}")
        return {"success": False, "error": str(e)}


def main():
    logger.info("Python Engine started")

    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue

            try:
                request = json.loads(line)
                command = request.get("command", "")
                data = request.get("data", {})

                response = handle_command(command, data)
                print(json.dumps(response), flush=True)

            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error: {e}")
                print(
                    json.dumps({"success": False, "error": "Invalid JSON"}), flush=True
                )

    except KeyboardInterrupt:
        logger.info("Python Engine stopped")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise


if __name__ == "__main__":
    main()
