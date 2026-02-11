# IP Infringement Analyzer - 구현 완료 보고서

> 지적재산권 침해 판단 데스크톱 애플리케이션

## 📋 프로젝트 개요

**목적**: 저작물과 침해 의심물을 비교 분석하여 저작권 침해 여부를 판단하는 레포트를 생성하는 데스크톱 애플리케이션

**대상 사용자**: 변리사, 변호사, 기업 법무팀, 저작권 보호 담당자, 콘텐츠 크리에이터

**핵심 가치**:
- 객관적 분석: 법적 판단기준에 기반한 체계적 분석
- 다양한 입력 지원: 파일, 텍스트, URL 다중 입력
- 전문적 레포트: 법적 검토 가능한 형식의 출력

---

## 🏗️ 시스템 아키텍처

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

### 기술 스택
- **Frontend**: Electron 28 + React 18 + TypeScript 5
- **UI**: Tailwind CSS
- **Build**: Vite + electron-vite
- **Database**: SQLite (better-sqlite3)
- **Analysis Engine**: Python 3.x
- **배포**: electron-builder (Windows/macOS/Linux)

---

## ✅ 구현된 기능

### Phase 1: 프로젝트 초기화 (완료)

| 항목 | 설명 |
|------|------|
| 프로젝트 설정 | Electron + React + TypeScript 통합 |
| 빌드 시스템 | Vite + electron-vite 설정 |
| UI 프레임워크 | Tailwind CSS 테마 시스템 |
| 데이터베이스 | SQLite 스키마 및 Repository 패턴 |
| IPC 구조 | Main/Renderer 간 안전한 통신 |

### Phase 2: 텍스트 분석 (완료)

#### 2.1 텍스트 전처리
- 한국어/영어 토큰화
- 문장 분리 및 정규화
- N-gram 생성
- 불용어 처리

#### 2.2 유사도 알고리즘
| 알고리즘 | 가중치 | 설명 |
|----------|--------|------|
| Levenshtein Distance | 20% | 문자열 편집 거리 |
| Cosine Similarity | 25% | TF-IDF 기반 문서 유사도 |
| Jaccard Similarity | 15% | 집합 기반 유사도 |
| SequenceMatcher | 40% | Python difflib 기반 |

#### 2.3 LCS (Longest Common Subsequence)
- 최장 공통 부분 수열 계산
- 유사 구간 자동 식별
- 유사도 기반 구간 분류 (동일/유사/의역/의심)

#### 2.4 법적 판단 엔진
- **저작물성 평가**:
  - 창작성 분석 (단어 수, 창작 지표)
  - 표현성 분석 (구조, 아이디어-표현 이분법)
  - 보호가능성 평가 (사실/데이터 비율)
  
- **실질적 유사성 평가**:
  - 기술적 유사도 기반 판단
  - 접촉 가능성 평가 (어휘 중첩률)
  - 아이디어-표현 이분법 적용

#### 2.5 레포트 생성
- 마크다운 형식 자동 생성
- 5단계 구성 (사건 개요 → 저작물성 → 실질적 유사성 → 법적 판단 → 결론)
- 한국어/영어 지원

### Phase 3: 이미지/코드 분석 (완료)

#### 3.1 이미지 분석
| 알고리즘 | 가중치 | 설명 |
|----------|--------|------|
| Perceptual Hash | 30% | pHash 기반 유사도 |
| SSIM | 30% | 구조적 유사성 지수 |
| Color Histogram | 20% | 색상 분포 비교 |
| Feature Matching | 20% | ORB 특징점 매칭 |

- OpenCV 기반 이미지 전처리
- 크기 정규화 및 포맷 변환

#### 3.2 OCR 통합
- **Tesseract OCR**: 기본 텍스트 추출 (kor+eng)
- **EasyOCR**: 고급 텍스트 추출 (한국어/영어)
- 이미지 내 텍스트 자동 추출 및 분석 연계

#### 3.3 코드 분석
- **AST (Abstract Syntax Tree)** 파싱
- **Code Fingerprint** 생성:
  - 구조 해시 (AST 노드 타입 기반)
  - 토큰 시퀀스 추출
  - 정규화된 코드 생성
- **유사도 계산**:
  - 구조 유사도 (AST 비교)
  - 토큰 유사도 (Jaccard)
- Python 기본 지원 (확장 가능)

### Phase 4: UI 고도화 및 레포트 (완료)

#### 4.1 결과 시각화
- 종합 유사도 게이지 (색상 코딩)
- 알고리즘별 상세 결과 바 차트
- 유사 구간 하이라이트 표시
- 법적 판단 결과 카드

#### 4.2 레포트 남ㄹ내기
- **Markdown**: 기본 레포트 다운로드
- **PDF**: reportlab 기반 PDF 생성
- **DOCX**: python-docx 기반 Word 문서

### Phase 5: 빌드 및 배포 (완료)

| 플랫폼 | 형식 | 스크립트 |
|--------|------|----------|
| Windows | NSIS Installer, Portable | `npm run build:win` |
| macOS | DMG, ZIP | `npm run build:mac` |
| Linux | AppImage, DEB | `npm run build:linux` |

- Python 엔진 자동 패키징 (extraResources)
- 코드 서명 및 자동 업데이트 설정

---

## 📁 프로젝트 구조

```
advisor/
├── docs/
│   ├── 01-plan/features/ip-infringement-analyzer.plan.md
│   └── 02-design/features/ip-infringement-analyzer.design.md
├── src/
│   ├── main/                      # Electron Main Process
│   │   ├── index.ts              # 앱 진입점
│   │   ├── preload.ts            # IPC 브리지
│   │   ├── ipc/index.ts          # IPC 핸들러
│   │   └── db/index.ts           # SQLite DB
│   ├── renderer/                  # React UI
│   │   ├── App.tsx               # 메인 컴포넌트
│   │   ├── components/
│   │   │   ├── FileUploadZone.tsx    # 파일 업로드
│   │   │   ├── AnalysisPanel.tsx     # 분석 진행 표시
│   │   │   └── ResultPanel.tsx       # 분석 결과
│   │   └── styles/
│   │       └── globals.css
│   └── preload/
│       └── index.ts              # 보안 IPC API
├── python-engine/                 # Python 분석 엔진
│   ├── core/
│   │   ├── preprocessor.py       # 텍스트 전처리
│   │   ├── similarity.py         # 유사도 알고리즘
│   │   ├── lcs.py                # LCS + 유사 구간
│   │   ├── text_analyzer.py      # 통합 텍스트 분석
│   │   ├── image_preprocessor.py # 이미지 전처리
│   │   ├── image_similarity.py   # 이미지 유사도
│   │   ├── image_analyzer.py     # 통합 이미지 분석
│   │   ├── ocr_engine.py         # OCR 텍스트 추출
│   │   ├── code_analyzer.py      # 코드 분석 (AST)
│   │   ├── legal_engine.py       # 법적 판단
│   │   ├── report_generator.py   # 레포트 생성
│   │   └── report_exporter.py    # PDF/DOCX 내보내기
│   ├── main.py                   # IPC 명령 핸들러
│   └── requirements.txt          # Python 의존성
├── package.json                   # 프로젝트 설정
├── electron.vite.config.ts       # Vite 설정
├── tsconfig.json                 # TypeScript 설정
├── tailwind.config.js            # UI 테마
└── README.md                     # 이 파일
```

---

## 🚀 실행 방법

### 개발 환경 설정

```bash
# 1. 저장소 클론
cd advisor

# 2. Node.js 의존성 설치
npm install

# 3. Python 가상환경 설정 (선택)
cd python-engine
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

### 개발 모드 실행

```bash
# Electron + React 개발 서버
npm run dev
```

### 프로덕션 빌드

```bash
# TypeScript 타입 체크 + 빌드
npm run build

# 특정 플랫폼 빌드
npm run build:win    # Windows
npm run build:mac    # macOS
npm run build:linux  # Linux
```

---

## 📝 주요 기능 사용법

### 1. 텍스트 분석

1. **파일 업로드**: 원저작물 파일 선택 (TXT, PDF 등)
2. **대상 업로드**: 침해 의심물 파일 선택
3. **분석 시작**: "분석 시작" 버튼 클릭
4. **결과 확인**: 
   - 종합 유사도 확인
   - 알고리즘별 세부 결과
   - 유사 구간 하이라이트
   - 법적 판단 (저작물성, 침해 가능성)
5. **레포트 다운로드**: Markdown 형식 저장

### 2. 이미지 분석

- 이미지 파일 업로드 (PNG, JPG)
- 시각적 유사도 + OCR 텍스트 유사도 통합 분석

### 3. 코드 분석

- 소스코드 파일 업로드
- AST 구조 비교 + 토큰 유사도 분석

---

## 🔧 Python 엔진 모듈

### Core Modules

| 모듈 | 기능 | 주요 클래스/함수 |
|------|------|------------------|
| `preprocessor.py` | 텍스트 전처리 | `TextPreprocessor.tokenize()` |
| `similarity.py` | 유사도 계산 | `SimilarityCalculator.calculate_weighted_similarity()` |
| `lcs.py` | LCS 및 구간 식별 | `LCSFinder.find_similar_sections()` |
| `text_analyzer.py` | 통합 텍스트 분석 | `TextAnalyzer.analyze()` |
| `legal_engine.py` | 법적 판단 | `LegalJudgmentEngine.evaluate_copyrightability()` |
| `report_generator.py` | 레포트 생성 | `ReportGenerator.generate()` |
| `image_analyzer.py` | 이미지 분석 | `ImageAnalyzer.analyze()` |
| `code_analyzer.py` | 코드 분석 | `CodeAnalyzer.analyze()` |

### IPC 명령

```python
# 텍스트 분석
{"command": "analyze-text", "data": {"original": "...", "target": "..."}}

# 이미지 분석
{"command": "analyze-image", "data": {"originalPath": "...", "targetPath": "..."}}

# 코드 분석
{"command": "analyze-code", "data": {"original": "...", "target": "...", "language": "python"}}

# 핑 테스트
{"command": "ping", "data": {}}
```

---

## 📊 데이터베이스 스키마

### 주요 테이블

| 테이블 | 설명 | 주요 컬럼 |
|--------|------|-----------|
| `cases` | 분석 사건 | id, title, status, created_at |
| `works` | 저작물 정보 | id, case_id, type, role, content |
| `analyses` | 분석 작업 | id, case_id, status, progress, result |
| `analysis_results` | 분석 결과 세부 | id, analysis_id, category, score |
| `reports` | 생성된 레포트 | id, analysis_id, content, format |
| `settings` | 사용자 설정 | key, value |

---

## ⚠️ 면책 조항

> **중요**: 본 애플리케이션은 기술적 유사성 분석 결과를 바탕으로 한 참고 자료입니다. 
> 최종적인 법적 판단은 법원이나 지식재산권 전문가의 검토가 필요합니다.
> 
> - 분석 결과는 법적 효력을 보장하지 않습니다.
> - 중요한 법적 결정은 반드시 전문가와 상담하세요.
> - 저작권 침해 여부는 복합적인 법적 요소를 고려해야 합니다.

---

## 🔄 향후 개선 사항

### Phase 6 예정 (향후 개발)

- [ ] 머신러닝 기반 유사도 모델 (Sentence-BERT)
- [ ] 이미지 스타일 전이 탐지
- [ ] 코드 클론 탐지 고도화
- [ ] 판례 데이터베이스 연동
- [ ] 협업 기능 (주석, 공유)
- [ ] 자동 업데이트 시스템
- [ ] 다국어 지원 확대
- [ ] 웹 버전 배포

---

## 📞 지원 및 문의

- **프로젝트명**: IP Infringement Analyzer
- **버전**: 1.0.0
- **개발**: IP Legal Tech Team
- **라이선스**: MIT

---

**개발 완료일**: 2026년 2월

**문서 버전**: 1.0
