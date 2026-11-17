---
name: chapter-study-deck
description: Make a picture-first Korean study deck for one chapter of an English technical book (or a long article) as a Slides artifact — AWS-architecture-style icon tiles whose colour is the role, group frames, arrows, almost no prose on screen; key terms stay in English with a one-line Korean gloss, examples are translated into Korean, read-aloud speaker notes carry the explanation. Fixed opening (cover → where the chapter sits in the book → 목차 → tile colour legend), a shared stylesheet, slide patterns that survived four rounds of reviewer comments, an offline preview script, and a comment loop (read artifact comments → fetch the live version → apply the rule to the whole deck → republish). Use whenever the user asks for 원서 스터디 슬라이드 · 챕터 스터디 덱 · 이 장 발표 자료 · 책 N장 슬라이드 · 그림 위주 슬라이드 · AWS 다이어그램처럼 슬라이드 · 스터디 발표 자료(책), or says 피드백 댓글 반영 · 댓글 반영 on such a deck. For a deck about a software tool use tool-study-deck; for a paper explained as a site use paper-explainer; for one hand-placed flow figure use icon-flow-figure.
---

# 챕터 스터디 덱

영어 기술서 한 장(章)을 스터디에서 발표할 덱으로 만든다. 화면은 그림이고 설명은 발표 노트에 둔다.
규칙과 부품은 한 덱을 댓글 77개로 네 번 고치면서 남은 것이다(`examples/ch03-error-analysis/`).

| 단계 | 하는 일 | 자세한 것 |
|---|---|---|
| 1. 원문 | 장의 절 목록, 용어, 예시, 표, 숫자를 원문에서 뽑는다 | §2 |
| 2. 뼈대 | 고정 도입 4장 + 절마다 1~3장 + 정리 1장 | §3 |
| 3. 초안 | `assets/deck.css` 와 부품으로 슬라이드를 쓴다 | `references/parts.md`, `references/rules.md` |
| 4. 미리보기 | `assets/shot.py` 로 넘침 · 줄 수 · 화살표 높이 확인 | §5 |
| 5. 게시 | Slides 아티팩트로 올리고 저장소에 사본을 둔다 | §6 |
| 6. 댓글 반영 | 댓글을 읽고 규칙으로 일반화해 덱 전체에 적용한다 | `references/review.md` |

---

## 1. 시작 전 결정 항목

사용자가 맡긴다고 했으면 기본값으로 진행하고 끝에 한 줄로 알린다.

| 항목 | 기본값 |
|---|---|
| 분량 | 15~21장 |
| 발표 노트 | 장마다 3~6문장, 합니다체 |
| 형식 | Slides 아티팩트(`project/deck.json` + `project/deck.css` + `project/slides/<id>.html`) |
| 겉모습 | `assets/deck.css` 그대로. 사용자가 디자인 시스템을 지정했으면 그것을 따르고 부품 배치만 가져온다 |
| 기존 덱 | 같은 장의 덱이 이미 있으면 새 덱을 따로 만들고 기존 덱은 건드리지 않는다 |
| 원문 위치 | 사용자가 준 경로. 번역본이 같이 있으면 예시 번역은 번역본 문장을 쓴다 |

## 2. 원문에서 뽑기

화면에 올라가는 사실은 원문에서 온 것이어야 한다. 쓰기 전에 다음을 원문에서 찾아 적어 둔다.

- 절 제목 목록(목차와 섹션 구분에 쓴다)과 책 전체의 장 제목(위치 슬라이드에 쓴다).
- 용어와 원문 정의 한 문장씩. 화면의 한글 풀이는 이 정의를 줄인 것이다.
- 예시 문장(질의, 프롬프트, 메모), 표, 숫자. 표는 원문 행과 값을 그대로 옮긴다.
- 장이 가리키는 앞 장의 그림이나 개념(예: 1장의 Lifecycle). 화면에는 "1장에서 소개된"까지만 적는다.

원문에 없는 것을 이해를 돕기 위해 만들면(곡선 모양, 가상의 점수, 예시 문장) 발표 노트에
"설명을 위해 만든 예"라고 적고, 끝 보고에서 원문에 없는 것 목록으로 따로 알린다.
숫자와 횟수는 원문 문장을 다시 찾아 확인한다(예: "two or three rounds"가 첫 회를 포함하는지).

## 3. 뼈대

도입 4장은 고정이다. 이 순서로 둔다.

| 순서 | 슬라이드 | 내용 | 예시 파일 |
|---|---|---|---|
| 1 | 표지 | 책 이름 · 장 번호, 장 제목(영어) + 한글, 아래에 이 장의 흐름 타일 4~5개 | `cover.html` |
| 2 | 책의 구성 | 책의 모든 장을 격자로, 이번 장만 강조 | `book.html` |
| 3 | 목차 | 제목은 `목차`. 번호 원 + 타일 + 영어 이름 + 한글 하위 항목 | `agenda.html` |
| 4 | 그림 읽는 법 | 타일 색 8개와 역할. 기호 설명은 넣지 않는다 | `legend.html` |

그 뒤는 절 순서를 따른다. 절마다 "이 절이 답하는 것 하나 = 슬라이드 한 장"으로 나눈다.
장 전체 흐름을 한 장으로 먼저 보여 주고(`flow.html`), 장 내내 쓰는 예시가 있으면 그 앞에 소개한다(`assistant.html`).
마지막은 이 장의 산출물 정리와 다음 장 제목이다(`outputs.html`).

슬라이드 왼쪽 위 표기는 `번호 · 섹션 이름`이다. 한 섹션에 서로 다른 개념이 둘 들어 있으면
슬라이드마다 그 슬라이드의 개념만 적는다(`4 · AXIAL CODING`, `4 · LABELING`). 묶어서 적으면 구분이 안 된다.

## 4. 초안 쓰기

- 문구 규칙은 `references/rules.md` 를 먼저 읽는다. 초안에서 가장 많이 어긴 것은 세 가지였다:
  용어에 한글 풀이가 없음, 예시가 영어로 남음, 글상자가 3줄.
- 부품과 배치 숫자는 `references/parts.md` 에 있다. 새 배치를 만들기 전에 같은 모양이 있는지 본다.
- 슬라이드 파일은 `<section id>` 하나이고 마지막 자식이 발표 노트 `<aside>` 다.
  스타일은 `deck.css` 의 class 로 쓰고, 한 곳에만 쓰는 값만 `style` 로 적는다.
- Slides 형식의 제약(글자 24px 이상, 공백에서만 줄바꿈, 아이콘 이름 목록, 한 div 에 좌표 고정 자식 24개 이하)은
  아티팩트를 만들 때 받는 형식 안내를 따른다. 아이콘 이름은 그 안내의 목록에 있는 것만 쓴다.

## 5. 미리보기

```bash
python3 <스킬경로>/assets/shot.py <덱 루트> <출력 폴더>   # sheet1.png … (4장씩)
```

덱 루트는 `project/` 를 담은 폴더다. 나온 그림을 읽어 다음을 확인한다.

- 화면 밖으로 넘치거나 겹치는 것이 없는가.
- 글상자와 캡션이 2줄 이하인가. 3줄이면 칸을 넓히거나 배치를 바꾼다.
- 화살표가 타일 가운데 높이에 오는가(`parts.md` 의 화살표 표).

미리보기에 나오지 않는 것 — 아이콘 모양, 화살촉, 좌표로 놓은 선, 웹 글꼴 — 은 확인하지 못했다고 보고에 적는다.

## 6. 게시와 사본

- 작업 폴더는 스크래치패드의 `<이름>/project/` 다. 게시는 Artifact 도구에 `root` = 그 폴더, 바뀐 파일만 보낸다.
- 덱 순서를 바꾸거나 장을 더하고 뺄 때만 `deck.json` 을 보낸다.
- 게시할 때마다 사용자 저장소의 덱 폴더(예: `decks/<장>-diagram/`)에 `project/` 내용을 동기화한다.
  스크래치패드는 지워질 수 있다. 커밋은 요청받았을 때만 한다.
- 덱은 비공개로 올라간다. 스터디원이 보려면 Share 메뉴로 공유해야 한다고 알린다.

## 7. 끝 보고

링크, 바뀐 점(표 하나), 직접 정한 것, 원문에 없는 것, 확인하지 못한 것(아이콘 · 선), 사본 위치 순서로 쓴다.
댓글에 질문이 있었으면 답을 맨 앞에 둔다.
