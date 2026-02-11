import ast
import hashlib
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class CodeFingerprint:
    structure_hash: str
    token_sequence: List[str]
    ast_nodes: List[str]
    normalized_code: str


class CodeAnalyzer:
    def __init__(self, language: str = "python"):
        self.language = language

    def analyze(self, original_code: str, target_code: str) -> Dict[str, Any]:
        try:
            original_normalized = self._normalize_code(original_code)
            target_normalized = self._normalize_code(target_code)

            original_fingerprint = self._generate_fingerprint(original_normalized)
            target_fingerprint = self._generate_fingerprint(target_normalized)

            similarity = self._calculate_similarity(
                original_fingerprint, target_fingerprint
            )

            return {
                "success": True,
                "similarity": similarity,
                "original_lines": len(original_code.split("\n")),
                "target_lines": len(target_code.split("\n")),
                "fingerprint_match": original_fingerprint.structure_hash
                == target_fingerprint.structure_hash,
            }

        except Exception as e:
            return {"success": False, "similarity": 0.0, "error": str(e)}

    def _normalize_code(self, code: str) -> str:
        lines = code.split("\n")
        normalized_lines = []

        for line in lines:
            line = line.strip()

            if line.startswith("#"):
                continue

            if "#" in line:
                line = line.split("#")[0].strip()

            if line:
                normalized_lines.append(line)

        return "\n".join(normalized_lines)

    def _generate_fingerprint(self, code: str) -> CodeFingerprint:
        try:
            tree = ast.parse(code)

            node_types = []
            for node in ast.walk(tree):
                node_types.append(type(node).__name__)

            ast_hash = hashlib.md5(",".join(node_types).encode()).hexdigest()

            tokens = self._tokenize(code)

            return CodeFingerprint(
                structure_hash=ast_hash,
                token_sequence=tokens,
                ast_nodes=node_types,
                normalized_code=code,
            )

        except SyntaxError:
            tokens = self._tokenize(code)
            token_hash = hashlib.md5(" ".join(tokens).encode()).hexdigest()

            return CodeFingerprint(
                structure_hash=token_hash,
                token_sequence=tokens,
                ast_nodes=[],
                normalized_code=code,
            )

    def _tokenize(self, code: str) -> List[str]:
        import re

        tokens = re.findall(r"\b\w+\b", code)
        return [t.lower() for t in tokens if not t.isdigit()]

    def _calculate_similarity(
        self, fp1: CodeFingerprint, fp2: CodeFingerprint
    ) -> float:
        structure_sim = 100.0 if fp1.structure_hash == fp2.structure_hash else 0.0

        tokens1 = set(fp1.token_sequence)
        tokens2 = set(fp2.token_sequence)

        if not tokens1 or not tokens2:
            token_sim = 0.0
        else:
            intersection = len(tokens1 & tokens2)
            union = len(tokens1 | tokens2)
            token_sim = (intersection / union) * 100 if union > 0 else 0.0

        return structure_sim * 0.4 + token_sim * 0.6
