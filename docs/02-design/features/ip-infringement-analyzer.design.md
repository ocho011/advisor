# [Design] IP Infringement Analyzer

> 지적재산권 침해 판단 도구 - 상세 설계 문서

---

## 1. 시스템 아키텍처

### 1.1 전체 구조

```
┌─────────────────────────────────────────────────────────────┐
│                    IP Infringement Analyzer                 │
│                      (Electron Application)                  │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Renderer   │  │   Main       │  │   Python     │      │
│  │   Process    │◄─┤   Process    │◄─┤   Engine     │      │
│  │  (React UI)  │  │  (Node.js)   │  │ (Analyzer)   │      │
│  └──────────────┘  └──────┬───────┘  └──────────────┘      │
│                           │                                  │
│                      ┌────▼──────┐                          │
│                      │  SQLite   │                          │
│                      │   (DB)    │                          │
│                      └───────────┘                          │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 프로세스 구조

| 프로세스 | 역할 | 기술 |
|----------|------|------|
| **Main** | 시스템 관리, 파일 I/O, DB | Node.js + Electron |
| **Renderer** | UI 렌더링, 사용자 상호작용 | React + TypeScript |
| **Python Engine** | 분석 알고리즘 실행 | Python 3.x |

### 1.3 IPC (Inter-Process Communication)

```typescript
// Main <-> Renderer
interface IpcChannels {
  // 파일 관련
  'file:upload': (files: File[]) => Promise<UploadResult>;
  'file:extract-text': (fileId: string) => Promise<string>;
  
  // 분석 관련
  'analysis:start': (params: AnalysisParams) => Promise<string>; // analysisId
  'analysis:progress': (analysisId: string) => Observable<Progress>;
  'analysis:result': (analysisId: string) => Promise<AnalysisResult>;
  
  // 레포트 관련
  'report:generate': (analysisId: string) => Promise<Report>;
  'report:export': (reportId: string, format: 'pdf'|'docx') => Promise<string>;
}

// Main <-> Python (Child Process)
interface PythonChannels {
  'python:analyze-text': (original: string, target: string) => Promise<TextAnalysis>;
  'python:analyze-image': (originalPath: string, targetPath: string) => Promise<ImageAnalysis>;
  'python:analyze-code': (originalCode: string, targetCode: string) => Promise<CodeAnalysis>;
}
```

---

## 2. 데이터 모델

### 2.1 Entity Relationship Diagram

```
┌──────────────────┐       ┌──────────────────┐       ┌──────────────────┐
│     Case         │       │    Work          │       │   Analysis       │
├──────────────────┤       ├──────────────────┤       ├──────────────────┤
│ id (PK)          │1──────N│ id (PK)          │1──────N│ id (PK)          │
│ title            │       │ caseId (FK)      │       │ workId (FK)      │
│ description      │       │ type             │       │ targetWorkId(FK) │
│ createdAt        │       │ title            │       │ type             │
│ updatedAt        │       │ content          │       │ status           │
│ status           │       │ filePath         │       │ result           │
└──────────────────┘       │ metadata         │       │ createdAt        │
                           └──────────────────┘       └──────────────────┘
                                                              │
                                                              │1
                                                              N
                                                       ┌──────────────────┐
                                                       │     Report       │
                                                       ├──────────────────┤
                                                       │ id (PK)          │
                                                       │ analysisId (FK)  │
                                                       │ content          │
                                                       │ format           │
                                                       │ generatedAt      │
                                                       └──────────────────┘
```

### 2.2 Database Schema (SQLite)

```sql
-- 사건 (분석 단위)
CREATE TABLE cases (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'draft' CHECK (status IN ('draft', 'analyzing', 'completed', 'archived')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 저작물 (원본 + 침해의심물)
CREATE TABLE works (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('text', 'image', 'code', 'mixed')),
    role TEXT NOT NULL CHECK (role IN ('original', 'target')),
    title TEXT NOT NULL,
    content TEXT,              -- 텍스트 내용 (또는 파일 경로)
    file_path TEXT,            -- 파일 저장 경로
    file_size INTEGER,
    file_hash TEXT,            -- 무결성 검증용
    metadata TEXT,             -- JSON 형태의 추가 정보
    extracted_text TEXT,       -- OCR/추출된 텍스트
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (case_id) REFERENCES cases(id) ON DELETE CASCADE
);

-- 분석 작업
CREATE TABLE analyses (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    original_work_id TEXT NOT NULL,
    target_work_id TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('text', 'image', 'code', 'mixed')),
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed')),
    progress INTEGER DEFAULT 0,
    result TEXT,               -- JSON 형태의 분석 결과
    error_message TEXT,
    started_at DATETIME,
    completed_at DATETIME,
    FOREIGN KEY (case_id) REFERENCES cases(id) ON DELETE CASCADE,
    FOREIGN KEY (original_work_id) REFERENCES works(id),
    FOREIGN KEY (target_work_id) REFERENCES works(id)
);

-- 분석 결과 세부 항목
CREATE TABLE analysis_results (
    id TEXT PRIMARY KEY,
    analysis_id TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN (
        'copyrightability',      -- 저작물성
        'substantial_similarity', -- 실질적 유사성
        'idea_expression',       -- 아이디어-표현 이분법
        'accessibility'          -- 접촉 가능성
    )),
    score REAL,                -- 0-100 점수
    verdict TEXT,              -- 판단 결과
    details TEXT,              -- JSON 상세 내용
    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE
);

-- 레포트
CREATE TABLE reports (
    id TEXT PRIMARY KEY,
    analysis_id TEXT NOT NULL UNIQUE,
    content TEXT NOT NULL,     -- 마크다운 형식
    html_content TEXT,         -- HTML 형식
    pdf_path TEXT,
    docx_path TEXT,
    generated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE
);

-- 사용자 설정
CREATE TABLE settings (
    key TEXT PRIMARY KEY,
    value TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 분석 이력 로그
CREATE TABLE analysis_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id TEXT,
    level TEXT CHECK (level IN ('info', 'warning', 'error')),
    message TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## 3. UI/UX 설계

### 3.1 화면 구성

```
┌─────────────────────────────────────────────────────────────────────┐
│  🏠 홈    │    📁 사건 관리    │    📊 분석    │    ⚙️ 설정    │ 🔍 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    메인 작업 영역                            │   │
│  │                                                             │   │
│  │  ┌─────────────────┐    ┌─────────────────┐                │   │
│  │  │  원저작물        │    │  침해 의심물     │                │   │
│  │  │                 │    │                 │                │   │
│  │  │  [파일 업로드]   │    │  [파일 업로드]   │                │   │
│  │  │  또는           │    │  또는           │                │   │
│  │  │  [텍스트 입력]   │    │  [텍스트 입력]   │                │   │
│  │  └─────────────────┘    └─────────────────┘                │   │
│  │                                                             │   │
│  │           [     🔍 분석 시작     ]                          │   │
│  │                                                             │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    최근 분석 기록                            │   │
│  │  • 사건 A - 2024.01.15 - 유사도 85%                          │   │
│  │  • 사건 B - 2024.01.14 - 유사도 42%                          │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 화면 흐름

```
[홈 화면]
    │
    ├─→ [새 분석 시작] ─→ [파일 업로드/입력 화면] ─→ [분석 진행] ─→ [결과 화면]
    │                                                                          │
    │                                                                          ▼
    │                                                               [레포트 생성/내보내기]
    │                                                                          │
    └──────────────────────────────────────────────────────────────────────────┘
    │
    └─→ [사건 목록] ─→ [사건 상세] ─→ [분석 결과] ─→ [레포트]
```

### 3.3 주요 컴포넌트

#### 3.3.1 FileUploadZone
```typescript
interface FileUploadZoneProps {
  accept: string[];                    // ['.pdf', '.txt', '.png']
  maxSize: number;                     // MB 단위
  maxFiles: number;
  onFilesSelected: (files: File[]) => void;
  onError: (error: UploadError) => void;
  allowTextInput: boolean;             // 텍스트 직접 입력 허용
  allowUrlInput: boolean;              // URL 입력 허용
}
```

#### 3.3.2 AnalysisProgress
```typescript
interface AnalysisProgressProps {
  analysisId: string;
  stages: AnalysisStage[];
  currentStage: number;
  overallProgress: number;
  onCancel: () => void;
  onComplete: (result: AnalysisResult) => void;
}

type AnalysisStage = {
  id: string;
  name: string;
  description: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  progress: number;
};
```

#### 3.3.3 SimilarityVisualizer
```typescript
interface SimilarityVisualizerProps {
  type: 'text' | 'image' | 'code';
  original: Work;
  target: Work;
  similarities: SimilarityMatch[];
  onSectionClick: (section: SimilarityMatch) => void;
}

interface SimilarityMatch {
  id: string;
  type: 'identical' | 'similar' | 'paraphrased' | 'suspected';
  originalRange: [number, number];      // 원본 내 위치
  targetRange: [number, number];        // 대상 내 위치
  similarity: number;                   // 0-100
  description?: string;
}
```

#### 3.3.4 ReportViewer
```typescript
interface ReportViewerProps {
  report: Report;
  onExport: (format: 'pdf' | 'docx') => void;
  onEdit: (section: string) => void;
  onPrint: () => void;
}
```

### 3.4 디자인 시스템

#### 색상 팔레트
```css
:root {
  /* Primary */
  --color-primary: #2563eb;           /* 파랑 - 메인 */
  --color-primary-light: #3b82f6;
  --color-primary-dark: #1d4ed8;
  
  /* Semantic */
  --color-success: #22c55e;           /* 녹색 - 저작물성 OK */
  --color-warning: #f59e0b;           /* 주황 - 주의 */
  --color-danger: #ef4444;            /* 빨강 - 침해 의심 */
  --color-info: #6b7280;              /* 회색 - 정보 */
  
  /* Similarity Levels */
  --color-similarity-high: #ef4444;   /* 80-100%: 높은 유사성 */
  --color-similarity-medium: #f59e0b; /* 50-79%: 중간 유사성 */
  --color-similarity-low: #22c55e;    /* 0-49%: 낮은 유사성 */
  
  /* Neutral */
  --color-bg: #ffffff;
  --color-bg-secondary: #f9fafb;
  --color-border: #e5e7eb;
  --color-text: #111827;
  --color-text-secondary: #6b7280;
}
```

#### 타이포그래피
```css
--font-sans: 'Inter', 'Noto Sans KR', sans-serif;
--font-mono: 'JetBrains Mono', 'Fira Code', monospace;

--text-xs: 0.75rem;
--text-sm: 0.875rem;
--text-base: 1rem;
--text-lg: 1.125rem;
--text-xl: 1.25rem;
--text-2xl: 1.5rem;
--text-3xl: 1.875rem;
```

---

## 4. 분석 엔진 설계

### 4.1 텍스트 분석 모듈

#### 4.1.1 알고리즘 구조
```python
class TextAnalyzer:
    """텍스트 유사도 분석 엔진"""
    
    def analyze(self, original: str, target: str) -> TextAnalysisResult:
        # 1. 전처리
        orig_processed = self.preprocess(original)
        target_processed = self.preprocess(target)
        
        # 2. 다중 알고리즘 적용
        results = {
            'levenshtein': self.levenshtein_similarity(orig_processed, target_processed),
            'cosine': self.cosine_similarity(orig_processed, target_processed),
            'jaccard': self.jaccard_similarity(orig_processed, target_processed),
            'sequence': self.sequence_matcher(orig_processed, target_processed),
            'semantic': self.semantic_similarity(orig_processed, target_processed),  # 옵션
        }
        
        # 3. 가중 평균 계산
        overall_similarity = self.calculate_weighted_score(results)
        
        # 4. 유사 구간 식별
        matches = self.find_similar_sections(original, target)
        
        return TextAnalysisResult(
            similarity=overall_similarity,
            matches=matches,
            algorithm_results=results,
            metadata={...}
        )
    
    def preprocess(self, text: str) -> ProcessedText:
        """텍스트 전처리"""
        # 토큰화
        tokens = self.tokenize(text)
        # 정규화
        normalized = self.normalize(tokens)
        # 불용어 제거
        filtered = self.remove_stopwords(normalized)
        return ProcessedText(tokens=filtered, original=text)
```

#### 4.1.2 유사도 알고리즘

| 알고리즘 | 용도 | 가중치 |
|----------|------|--------|
| Levenshtein Distance | 문자열 편집 거리 | 20% |
| Cosine Similarity | TF-IDF 기반 문서 유사도 | 25% |
| Jaccard Similarity | 집합 기반 유사도 | 15% |
| SequenceMatcher | Python difflib | 25% |
| Semantic Similarity | 의미적 유사성 (Sentence-BERT) | 15% |

### 4.2 이미지 분석 모듈

```python
class ImageAnalyzer:
    """이미지 유사도 분석 엔진"""
    
    def analyze(self, original_path: str, target_path: str) -> ImageAnalysisResult:
        # 1. 이미지 로드 및 전처리
        img1 = self.load_image(original_path)
        img2 = self.load_image(target_path)
        
        # 2. 특징 추출
        features = {
            'perceptual_hash': self.perceptual_hash(img1, img2),
            'color_histogram': self.color_histogram_comparison(img1, img2),
            'structural_similarity': self.ssim(img1, img2),
            'feature_matching': self.feature_matching(img1, img2),
        }
        
        # 3. OCR 텍스트 추출 (이미지 내 텍스트)
        text1 = self.extract_text(img1)
        text2 = self.extract_text(img2)
        if text1 and text2:
            features['text_similarity'] = self.text_analyzer.analyze(text1, text2)
        
        # 4. 종합 점수 계산
        overall = self.calculate_image_similarity(features)
        
        return ImageAnalysisResult(...)
```

### 4.3 코드 분석 모듈

```python
class CodeAnalyzer:
    """소스코드 유사도 분석 엔진"""
    
    def analyze(self, original_code: str, target_code: str, language: str) -> CodeAnalysisResult:
        # 1. 정규화 (주석/공백 제거, 변수명 일반화)
        norm1 = self.normalize_code(original_code, language)
        norm2 = self.normalize_code(target_code, language)
        
        # 2. AST 비교
        ast_similarity = self.compare_ast(norm1, norm2, language)
        
        # 3. 코드 지문 (Code Fingerprint)
        fingerprint_sim = self.compare_fingerprints(norm1, norm2)
        
        # 4. 토큰 기반 비교
        token_sim = self.compare_tokens(norm1, norm2)
        
        return CodeAnalysisResult(...)
```

### 4.4 판단 기준 모듈

```python
class LegalJudgmentEngine:
    """법적 판단 기준 엔진"""
    
    def evaluate_copyrightability(self, work: Work) -> CopyrightabilityResult:
        """저작물성 판단"""
        checks = {
            'originality': self.check_originality(work),
            'expression': self.check_expression(work),
            'protectable': self.check_protectable_subject_matter(work),
        }
        
        return CopyrightabilityResult(
            is_copyrightable=all(checks.values()),
            details=checks,
            reasoning=self.generate_reasoning(checks)
        )
    
    def evaluate_substantial_similarity(
        self, 
        original: Work, 
        target: Work,
        technical_similarity: float
    ) -> SubstantialSimilarityResult:
        """실질적 유사성 판단"""
        
        # 기술적 유사도 기반 초기 판단
        if technical_similarity >= 80:
            likelihood = 'high'
        elif technical_similarity >= 50:
            likelihood = 'medium'
        else:
            likelihood = 'low'
        
        # 법적 요소 추가 검토
        factors = {
            'total_concept_and_feel': self.assess_concept_feel(original, target),
            'accessibility': self.assess_accessibility(original, target),
            'idea_expression': self.check_idea_expression_dichotomy(original, target),
        }
        
        return SubstantialSimilarityResult(
            likelihood=likelihood,
            technical_score=technical_similarity,
            legal_factors=factors,
            verdict=self.generate_verdict(likelihood, factors)
        )
```

---

## 5. 레포트 템플릿

### 5.1 레포트 구조

```markdown
# 저작권 침해 분석 레포트

## 1. 사건 개요
### 1.1 분석 정보
- **분석 ID**: {{analysis.id}}
- **분석 일시**: {{analysis.createdAt}}
- **사건 제목**: {{case.title}}

### 1.2 원저작물 정보
| 항목 | 내용 |
|------|------|
| 제목 | {{originalWork.title}} |
| 유형 | {{originalWork.type}} |
| 크기 | {{originalWork.fileSize}} |
| 해시 | {{originalWork.fileHash}} |

### 1.3 침해 의심물 정보
| 항목 | 내용 |
|------|------|
| 제목 | {{targetWork.title}} |
| 유형 | {{targetWork.type}} |
| 크기 | {{targetWork.fileSize}} |

---

## 2. 저작물성 검토

### 2.1 창작성 분석
- **판단**: {{copyrightability.originality.verdict}}
- **점수**: {{copyrightability.originality.score}}/100
- **근거**: {{copyrightability.originality.reasoning}}

### 2.2 표현성 분석
- **판단**: {{copyrightability.expression.verdict}}
- **설명**: {{copyrightability.expression.description}}

### 2.3 보호범위 판단
{{copyrightability.protectionScope}}

---

## 3. 실질적 유사성 분석

### 3.1 종합 유사도
<div class="similarity-meter">
  <div class="meter-fill" style="width: {{similarity.overall}}%"></div>
  <span class="meter-value">{{similarity.overall}}%</span>
</div>

### 3.2 세부 분석 결과
| 검사 항목 | 유사도 | 비고 |
|-----------|--------|------|
| {{algorithm.name}} | {{algorithm.similarity}}% | {{algorithm.note}} |

### 3.3 유사 구간 상세
{{#each matches}}
#### 유사 구간 {{@index}}
- **유형**: {{type}}
- **유사도**: {{similarity}}%
- **원본 위치**: {{originalRange}}
- **대상 위치**: {{targetRange}}
- **설명**: {{description}}
{{/each}}

---

## 4. 법적 판단

### 4.1 침해 가능성 평가
- **종합 판단**: {{legalAssessment.verdict}}
- **신뢰도**: {{legalAssessment.confidence}}

### 4.2 관련 법리
{{legalAssessment.legalPrinciples}}

### 4.3 유사 판례
{{#each precedents}}
- {{name}}: {{summary}}
{{/each}}

---

## 5. 결론 및 권고사항

### 5.1 결론
{{conclusion.summary}}

### 5.2 권고사항
{{#each recommendations}}
{{@index}}. {{text}}
{{/each}}

### 5.3 주의사항
> **면책 조항**: 본 분석은 기술적 유사성 분석 결과를 바탕으로 한 참고 자료입니다. 
> 최종적인 법적 판단은 법원이나 전문가의 검토가 필요합니다.

---

**분석 시스템**: IP Infringement Analyzer v1.0
**생성 일시**: {{report.generatedAt}}
```

---

## 6. API 명세

### 6.1 내부 API (Main Process)

```typescript
// /src/main/api/analysis.ts

/**
 * 분석 작업 생성
 * POST /api/analysis
 */
interface CreateAnalysisRequest {
  caseId: string;
  originalWorkId: string;
  targetWorkId: string;
  analysisType: 'text' | 'image' | 'code' | 'mixed';
  options?: AnalysisOptions;
}

interface CreateAnalysisResponse {
  analysisId: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  estimatedTime: number; // seconds
}

/**
 * 분석 결과 조회
 * GET /api/analysis/:id
 */
interface GetAnalysisResponse {
  id: string;
  status: AnalysisStatus;
  progress: number;
  result?: AnalysisResult;
  error?: AnalysisError;
}

/**
 * 레포트 생성
 * POST /api/reports
 */
interface CreateReportRequest {
  analysisId: string;
  format: 'markdown' | 'html' | 'pdf' | 'docx';
  template?: string;
}

interface CreateReportResponse {
  reportId: string;
  downloadUrl: string;
  expiresAt: string;
}
```

### 6.2 Python Engine API

```python
# analyzer/engine/api.py

from typing import Protocol
from dataclasses import dataclass

@dataclass
class AnalysisRequest:
    work_type: str  # 'text', 'image', 'code'
    original: str   # content or path
    target: str     # content or path
    options: dict   # additional options

@dataclass
class AnalysisResponse:
    success: bool
    similarity: float  # 0-100
    matches: list
    details: dict
    error: str = None

class AnalyzerEngine(Protocol):
    """분석 엔진 인터페이스"""
    
    def analyze(self, request: AnalysisRequest) -> AnalysisResponse:
        ...
    
    def get_capabilities(self) -> dict:
        """엔진 기능 정보"""
        ...
    
    def validate_input(self, request: AnalysisRequest) -> tuple[bool, str]:
        """입력 유효성 검증"""
        ...
```

---

## 7. 보안 설계

### 7.1 데이터 보안

| 항목 | 방안 |
|------|------|
| **저작물 저장** | 로컬 파일시스템에만 저장, 외부 전송 금지 |
| **암호화** | 민감 저작물 AES-256 암호화 저장 |
| **접근 제어** | OS 수준 파일 권한 관리 |
| **로그 관리** | 개인정보 마스킹, 로컬 보관 |

### 7.2 분석 프로세스 보안

```
[사용자 입력]
    ↓
[입력 검증] ───→ [악성 파일 탐지] ───→ ❌ 차단
    ↓
[샌드박스 처리] ───→ [격리된 환경에서 분석]
    ↓
[결과 생성] ───→ [민감정보 마스킹]
    ↓
[로컬 저장]
```

---

## 8. 구현 순서

### 8.1 Phase 1: 프로젝트 구조 (Week 1-2)

```
Week 1:
├── 프로젝트 초기화
│   ├── Electron + React + TypeScript 설정
│   ├── Python 환경 설정
│   └── SQLite DB 설정
├── 기본 UI 레이아웃
│   ├── 메인 윈도우
│   ├── 네비게이션
│   └── 테마 시스템
└── IPC 기본 구조

Week 2:
├── 파일 업로드 기능
│   ├── 드래그앤드롭
│   ├── 파일 검증
│   └── 저장 관리
├── 데이터 모델 구현
│   ├── SQLite 스키마
│   ├── Repository 패턴
│   └── TypeORM 설정
└── Python 연동
    ├── Child Process 통신
    └── 기본 분석 테스트
```

### 8.2 Phase 2: 텍스트 분석 (Week 3-5)

```
Week 3:
├── 텍스트 전처리
│   ├── 토큰화 (한국어/영어)
│   ├── 정규화
│   └── 불용어 처리
└── 유사도 알고리즘
    ├── Levenshtein
    └── Cosine Similarity

Week 4:
├── 고급 유사도
│   ├── Jaccard
│   ├── SequenceMatcher
│   └── Semantic (옵션)
├── 유사 구간 식별
│   ├── LCS (Longest Common Subsequence)
│   └── Diff 하이라이트
└── 통합 분석 엔진

Week 5:
├── 저작물성 판단
│   ├── 창작성 체크
│   └── 표현성 체크
├── 레포트 생성
│   ├── 기본 템플릿
│   └── 마크다운 출력
└── UI 통합
    ├── 분석 진행 표시
    └── 결과 시각화
```

### 8.3 Phase 3: 이미지/코드 분석 (Week 6-8)

```
Week 6-7: 이미지 분석
├── 이미지 전처리
├── Perceptual Hash
├── Color Histogram
├── SSIM
├── Feature Matching (ORB)
└── OCR 통합

Week 8: 코드 분석
├── AST 파싱
├── 코드 정규화
├── Fingerprint 생성
└── 토큰 비교
```

### 8.4 Phase 4: 고도화 (Week 9-10)

```
Week 9:
├── 레포트 고도화
│   ├── PDF 내보내기
│   ├── DOCX 내보내기
│   └── 전문 템플릿
├── 판례 DB
│   ├── 샘플 데이터
│   └── 검색 기능
└── 설정 기능

Week 10:
├── 성능 최적화
│   ├── 캐싱
│   ├── 병렬 처리
│   └── 메모리 관리
└── 테스트
    ├── 단위 테스트
    └── 통합 테스트
```

### 8.5 Phase 5: 배포 (Week 11-12)

```
Week 11:
├── 사용자 테스트
├── 버그 수정
└── 문서화

Week 12:
├── 패키징
│   ├── Windows (.exe)
│   ├── macOS (.dmg)
│   └── Linux (.AppImage)
└── 배포
```

---

## 9. 테스트 전략

### 9.1 테스트 유형

| 유형 | 도구 | 범위 |
|------|------|------|
| Unit Test | Jest (TS), pytest (Python) | 개별 함수/모듈 |
| Integration Test | Playwright | IPC, API 통합 |
| E2E Test | Playwright | 사용자 시나리오 |
| Performance Test | k6 / Lighthouse | 성능 벤치마크 |

### 9.2 테스트 데이터

```
test/fixtures/
├── text/
│   ├── sample_original.txt
│   ├── sample_similar.txt
│   ├── sample_different.txt
│   └── sample_paraphrased.txt
├── image/
│   ├── logo_original.png
│   ├── logo_modified.png
│   └── photo_different.jpg
└── code/
    ├── code_original.py
    ├── code_copied.py
    └── code_independent.py
```

---

## 10. 배포 및 운영

### 10.1 빌드 설정

```json
// package.json
{
  "build": {
    "appId": "com.yourcompany.ip-analyzer",
    "productName": "IP Infringement Analyzer",
    "directories": {
      "output": "dist"
    },
    "files": [
      "build/**/*",
      "python-engine/**/*",
      "node_modules/**/*"
    ],
    "mac": {
      "target": ["dmg", "zip"]
    },
    "win": {
      "target": ["nsis", "portable"]
    },
    "linux": {
      "target": ["AppImage", "deb"]
    }
  }
}
```

### 10.2 업데이트 메커니즘

```
[Electron Auto Updater]
├── GitHub Releases 연동
├── 자동 업데이트 확인
├── 수동 업데이트 옵션
└── 롤백 메커니즘
```

---

## 11. 참고 자료

### 11.1 관련 라이브러리

| 용도 | 라이브러리 | 라이센스 |
|------|-----------|----------|
| 유사도 계산 | `difflib`, `fuzzywuzzy` | PSF |
| NLP | `konlpy`, `nltk` | Apache 2.0 |
| 이미지 처리 | `opencv-python`, `PIL` | BSD |
| OCR | `pytesseract`, `easyocr` | Apache 2.0 |
| PDF 생성 | `reportlab`, `weasyprint` | BSD |
| DOCX 생성 | `python-docx` | MIT |

### 11.2 참고 판례

1. **대법원 2011. 4. 14. 선고 2010도9395**
   - 실질적 유사성 판단 기준

2. **대법원 2019. 5. 30. 선고 2017다236126**
   - 저작물성 요건 판단

3. **대법원 2020. 6. 11. 선고 2019다230669**
   - 아이디어-표현 이분법 적용

---

**문서 버전**: 1.0  
**작성일**: 2026-02-11  
**작성자**: Development Team
