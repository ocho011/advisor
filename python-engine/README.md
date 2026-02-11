# IP Infringement Analyzer - Python Engine

Python 기반 분석 엔진 모듈

## 구조

```
python-engine/
├── core/
│   ├── __init__.py
│   ├── text_analyzer.py      # 텍스트 유사도 분석
│   ├── image_analyzer.py     # 이미지 유사도 분석
│   ├── code_analyzer.py      # 코드 유사도 분석
│   └── legal_engine.py       # 법적 판단 엔진
├── utils/
│   ├── __init__.py
│   ├── file_parser.py        # 파일 파싱 유틸리티
│   └── similarity.py         # 유사도 계산 유틸리티
├── api/
│   ├── __init__.py
│   └── server.py             # IPC 서버
├── requirements.txt
└── main.py                   # 진입점
```

## 설치

```bash
pip install -r requirements.txt
```

## 실행

```bash
python main.py
```
