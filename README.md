# 지도 위 최단 경로 탐색 알고리즘 비교 분석 (BFS · 다익스트라 · A*)

- **학번 / 이름:** 2026193024 박동빈
- **저장소 URL:** https://github.com/pdb0211/pdb-algorithm-proj

## 1. 프로젝트 개요
가중치가 존재하는 다양한 2차원 격자 지도(`grid_road`, `random_obstacle`, `maze`) 환경에서 **BFS**, **다익스트라(Dijkstra)**, **A\*** 알고리즘의 수행 시간, 방문 노드 수, 최대 큐 크기, 총 이동 비용을 비교·분석합니다.

## 2. 디렉토리 구조
```text
├── src/
│   ├── map_generator.py      # 3가지 맵 유형(격자 도로망, 무작위 장애물, 미로) 생성기
│   ├── algorithms.py         # BFS, 다익스트라, A* 구현 및 4대 지표 측정 모듈
│   ├── benchmark.py          # 맵 유형·크기별 30회 반복 벤치마크 및 CSV 저장
│   ├── plot_metrics.py       # 벤치마크 결과 비교 그래프(PNG) 생성
│   └── visualize_search.py   # 동일 지도 위 탐색 영역 및 최종 경로 시각화
├── results/
│   ├── benchmark_results.csv # 30회 반복 측정 평균 결과 데이터
│   └── figures/              # 보고서 수록 그래프 및 탐색 시각화 이미지
├── requirements.txt
└── README.md


3. 실행 환경 및 방법
패키지 설치
Bash
python3 -m pip install -r requirements.txt
벤치마크 실행 및 결과 생성
Bash
# 1) 30회 반복 벤치마크 실행 (results/benchmark_results.csv 생성)
python3 src/benchmark.py

# 2) 결과 비교 그래프 및 탐색 영역 시각화 이미지 생성 (results/figures/ 내 저장)
python3 src/plot_metrics.py
python3 src/visualize_search.py

#### ③ GitHub 원격 저장소에 커밋 및 푸시
Codespaces 터미널에서 아래 명령어를 입력해 로컬 작업물을 GitHub `main` 브랜치로 올립니다.

```bash
git status
git add .
git commit -m "Add shortest path benchmark code, results, and README"
git push origin main
