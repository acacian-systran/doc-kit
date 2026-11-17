# 부품과 배치

`assets/deck.css` 의 class 와, 그것으로 만든 슬라이드 모양이다. 마크업은 `examples/ch03-error-analysis/project/slides/` 의
파일을 열어 그대로 가져다 고친다. 캔버스는 1920×1080, 여백 128px, 안쪽 1664×824 다.

## 슬라이드 틀

```html
<section id="ID" data-transition="fade">
<p class="eyebrow">2 · TRACES</p>
<h2 class="title">제목</h2>
<p class="sub">제목 아래 한 줄 (용어 풀이나 이 장면의 조건)</p>
<div class="stage">
  <!-- 그림 -->
</div>
<aside>발표 노트</aside>
</section>
```

`.stage` 가 남은 높이를 차지하고 그림을 세로 가운데에 둔다. 쪽 번호는 `section::after` 가 그린다.
표지와 정리 슬라이드는 `class="soft"`(옅은 바탕)를 더한다.
높이 예산: eyebrow 38 + title 85 + sub 48 + 간격 40 → 그림에 쓸 수 있는 높이는 약 610px(sub 없으면 660px).

## 색 = 역할

| class | 색 | 역할 |
|---|---|---|
| `t-in` | `#5F6B7A` | 사용자 · 입력 |
| `t-data` | `#3F8624` | 데이터 |
| `t-llm` | `#01A88D` | LLM |
| `t-tool` | `#2E73B8` | 도구 |
| `t-human` | `#ED7100` | 사람의 작업 |
| `t-fail` | `#DD344C` | 실패 |
| `t-out` | `#8C4FFF` | 분석 결과 |
| `t-mute` | `#AAB7B8` | 제외 · 미사용 |

테두리(`g-…`)와 탭(`tab-…`)도 같은 이름을 쓴다. 다른 책에서 역할이 다르면 이름은 두고 뜻만 범례 슬라이드에서 다시 정한다.

## 타일과 캡션

- `.tile`(144px) + `.ti` 아이콘, `.tile-s`(80px) + `.ti-s`.
- `.node` = 타일 + 캡션 묶음(폭 200, `.node-w` 260, `.node-n` 160).
- 캡션은 높이가 고정이다: `.cap1`(영어 한 줄, 36px), `.cap2`(영어 `.nl` + 한글 `.ns`, 76px).
  기본은 `.cap2` 다. 한 줄에 있는 노드는 모두 같은 캡션 종류를 쓴다.
- 캡션 글자는 줄바꿈하지 않으므로 노드 폭보다 길면 양옆으로 넘친다. 이웃 캡션과 닿지 않게 줄인다.

## 화살표 — 타일 가운데에 맞추기

줄(`.row`)은 세로 가운데 정렬이라, 캡션이 달린 노드 옆의 화살표는 캡션 높이의 절반만큼 아래로 내려간다.
`margin-bottom` 으로 올린다.

| 옆 노드 | 화살표 class | margin-bottom |
|---|---|---|
| 캡션 없음(타일만) | `.arr`(72px), `.arr-s`(48px) | 0 |
| `.cap1` | `.arr1`, `.arr1n`(40px), `.arrs1` | 48px |
| `.cap2` | `.arr2`, `.arrs2` | 88px |
| 번호 원(`.step`) + 타일 + `.cap2` | `.arr` + `style="margin-bottom:32px"` | 32px |
| 작은 타일 + 두 줄 캡션(`.cap-s` + `.ns`) | `.arrs-c` | 72px |

계산: (타일 아래에 붙은 높이 − 타일 위에 붙은 높이) = margin-bottom. 캡션은 높이 + 간격 12px.
아래 방향은 `.arr-d`(높이 40px), 축 표시용 긴 선은 `.arr-long`.
좌표로 놓는 선(`x1 y1 x2 y2`)은 되돌아오는 선처럼 흐름 배치로 안 되는 곳에만 쓴다(`lifecycle.html`).

## 테두리와 탭

`.grp`(실선 테두리, 안쪽 여백 56/32) 안 첫 자식으로 `.tab`(왼쪽 위 라벨, 폭을 `style="width"` 로 지정)을 둔다.
`.grp-dash` 는 점선(반복 구간 · 제외 구간), `.grp-col` 은 세로 쌓기, `.grp-tight` 는 아래 여백을 줄인 것이다.
테두리 안에 테두리를 넣어 범위와 그 안의 묶음을 함께 보여 줄 수 있다(`first-failure.html`).

## 글 조각

| class | 용도 |
|---|---|
| `.q`, `.q-s` | 예시 질의 말풍선(28px, 24px) |
| `.note`, `.note-s` | 사람이 쓴 메모(노란 메모지) |
| `.chip`, `.chip-on`, `.chip-out`, `.chip-dash`, `.chip-dim` | 값 칸, 선택된 값, 결과 이름, 비어 있는 값, 표 머리 |
| `.pill`, `.pill-out`, `.pill-fail` | 문구 앞 라벨 |
| `.lbl`, `.lbl-fail` | 그림 안 작은 라벨(24px 굵게) |
| `.dt` + `.dd` | 제목(28px 굵게) + 내용(24px) 두 단 |
| `.gloss` | 하단 용어 풀이(좌측 정렬). `<b>용어</b>: 풀이` |
| `.rowlbl` | 표 왼쪽 행 이름(오른쪽 정렬) |
| `.big`, `.h3` | 큰 숫자와 그 설명 |
| `.step`, `.step-on`, `.step-fail` | 번호 원 |
| `.who` | 사람 한 명을 나타내는 글자 타일(A, B, C) |

## 슬라이드 모양

| 모양 | 쓰는 때 | 예시 파일 |
|---|---|---|
| 흐름 한 줄 | 단계가 4~7개인 과정. 반복 구간은 점선 테두리 | `flow.html`, `trace.html` |
| 시스템 구성 | 사용자 → LLM ↔ 도구들. 위에 예시 질의 | `assistant.html` |
| 루프 | 되돌아오는 선이 있는 3단계 | `lifecycle.html` |
| 곡선 + 숫자 | 기준 하나와 멈추는 조건. SVG 곡선 위에 글자를 좌표로 얹는다 | `saturation.html` |
| 두 경로 → 한 결과 | 얻는 방법이 둘인 것 | `sources.html` |
| 입력 → LLM → 결과 묶음 | 나쁜 예. 결과 묶음은 빨간 테두리 | `naive.html` |
| 표 → 조합 → 문장 | 머리가 검은 값 표, 고른 값, 만든 문장을 세로로 | `tuples.html` |
| 3열 행 | 입력 · 일어난 일(제목 + 내용) · 사람의 메모 | `open-coding.html` |
| 범위 테두리 안의 앞뒤 | 한 기록 안의 첫 실패와 뒤따른 실패 | `first-failure.html` |
| 메모 → 묶음 | 왼쪽 메모 여러 장, 오른쪽 이름 붙은 묶음 | `axial.html` |
| 단계별 역할 | 단계마다 누가 하는지(사람 · LLM) | `llm-role.html` |
| 0/1 표 | 원문 표를 격자로. 맨 아래 합계 행 | `labeling.html` |
| 합치기 · 나누기 · 추가 | 분류를 고치는 세 가지 동작 | `iteration.html` |
| 실수 → 대안 4행 | 왼쪽 실수(빨강), 오른쪽 대안(초록), 항목마다 예시 | `pitfalls.html` |
| 행 이름 있는 비교 | 두 방식을 같은 행으로 비교, 열 바탕색으로 구분 | `likert.html` |
| 산출물 정리 | 결과물 3개, 가장 중요한 것에 테두리 | `outputs.html` |

격자는 `style="display:grid; grid-template-columns:… ; gap:…"` 로 열 폭을 px 로 적는다.
열 폭 합 + 간격이 1664px 를 넘지 않게 먼저 더해 본다.
