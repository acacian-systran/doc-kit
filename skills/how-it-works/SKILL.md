---
name: how-it-works
description: Build a Korean "동작 원리" page — one HTML file that explains how a feature or process works to someone seeing it for the first time, by carrying ONE worked example from input to final screen. Fixed order — result comparison (before/after or variant by variant) → a horizontal summary flow of at most 7 steps with every ending coloured (완료 · 일부 · 실패) → one section per step showing the example being transformed → pass/fail cards side by side for every check → what the user actually sees for each ending → limits. Raw strings and code evidence (file:line) stay folded; made-up examples are labelled as such. The author writes only an HTML fragment; a script lays out the flow from col/row numbers, inlines the style, and a checker catches small text, overflow, missing evidence, missing example labels and dead file:line references. Use when the user asks for 동작 원리 설명 페이지 · 어떻게 동작하는지 페이지로 · 처음 보는 사람용 설명 · 예시로 따라가는 설명 · 단계별 설명 페이지 · 서식 이중체크 페이지처럼 · how it works page, or says a diagram or viewer is hard to read and wants the process explained. For a map of structure edited as source use mermaid-diagram (its viewer can link to this page); for a code diff use explain-diff-html; for a parameter to play with or an answer in chat use explain-ladder; for a paper use paper-explainer.
---

# 동작 설명 페이지 (how-it-works)

처음 보는 사람이 **예시 하나를 끝까지 따라가며** 기능의 동작을 이해하는 HTML 한 장을 만든다.
그림 뷰어는 구조를 찾아보는 지도이고, 이 페이지는 읽는 글이다. 둘은 서로 링크한다.

| 파일 | 무엇 |
|---|---|
| `references/parts.md` | 부품(비교 · 흐름도 · 표시 · 카드 · 넘겨 보기 …)의 HTML 과 흐름도 JSON. **쓰기 전에 읽는다** |
| `examples/mention.src.html` | 가장 작은 예시(가상 코드). 처음 만들 때 복사한다. 만든 결과는 `mention.html` |
| `assets/build.py` | 본문 조각 → 페이지. 흐름도 좌표 계산, 차례, CSS · JS 인라인 |
| `assets/check.py` | 브라우저 검사(playwright). `--root` 로 근거의 `파일:줄` 이 있는지도 본다 |

## 1. 코드를 읽고 표를 만든다

기억이나 이전 그림이 아니라 코드에서 뽑는다. 표의 열: 단계 · 받는 것 · 하는 일 · 내보내는 것 · 실패하면 · `파일:줄`.

- **끝나는 경우를 모두 찾는다.** 완료만이 아니라 일부만 된 경우, 실패, 시작도 안 한 경우. 오류를 삼키는 `catch`,
  건너뛰는 `continue`, 알림 없는 `null` 반환이 흔한 자리다. 사용자에게 보이는 문구는 코드에서 그대로 옮긴다.
- **코드로 확인하지 못한 동작은 추론이라고 적는다** — `<span class="guess">추론 · 실행 확인 안 함</span>`.

## 2. 예시 하나를 고른다

이 페이지의 읽기 쉬움은 거의 여기서 정해진다. 조건:

- 두세 줄 안에 들어온다. 모든 단계를 지나며 **단계마다 눈에 보이게 바뀐다**.
- 방식들의 차이(기존과 새 방식, 앱마다)가 이 예시의 결과에서 드러난다.
- 첫 비교부터 결과 화면까지 같은 예시를 쓴다. 특정 검사에 걸리지 않을 때만 그 자리에서 다른 예시를 쓰고, 이유를 한 줄 적는다.

실행 기록이 있으면 실제 값을 쓰고 조건(날짜 · 환경)을 적는다. 없으면 `만든 예시` 라고 표시한다.
만든 번역문 · 응답 · 숫자를 측정한 것처럼 쓰지 않는다.

## 3. 쓴다 — 순서 고정

1. **결과 비교**(`header .cmp`) — 입력 한 줄과 방식별 결과. 설명보다 먼저 온다. 틀린 곳은 물결 밑줄.
2. **전체 흐름** — 가로 한 장. 단계 상자는 7개까지, 끝나는 경우는 모두 색으로. 주의사항 · 설정 파일 · 초기화는 넣지 않고
   아래 절이나 mermaid 그림에 둔다. 상자를 누르면 그 절로 간다.
3. **단계 절** — 단계마다 하나. 설명 한두 문장 뒤에 예시가 바뀌는 모습. 바뀐 곳만 강조한다.
   - 검사가 있으면 통과 · 실패를 나란히. 검사가 셋 이상이면 넘겨 보기(`.walk`).
   - 실패가 다음 단계로 이어지면 `.branch` 로 잇는다.
4. **결과 화면** — 끝나는 경우마다 사용자가 실제로 보는 것.
5. **한계** — 이름 하나, 설명 한두 문장, 가능하면 예시.

글은 짧은 평서문으로 쓴다. 상자 · 카드 제목은 명사형 용어. 같은 것은 끝까지 같은 이름으로 부른다.
처음 보는 용어는 본문에 풀어 쓰지 않고 `.term` tooltip 으로 단다. 원본 문자열과 코드 근거는 접어 둔다.

**방향:** 요약 흐름도만 가로다. 자세한 그림(mermaid)은 세로를 유지한다.

## 4. 만들고 검사한다

```bash
S=<스킬 경로>/assets
python3 $S/build.py <이름>-설명.src.html -o <이름>-설명.html
python3 $S/check.py <이름>-설명.html --root <소스 폴더> --shot <임시 폴더>   # 실패 0
```

검사가 보지 못하는 것은 스크린숏을 열어 직접 본다.

- 비교 표만 읽고 무엇을 하는 기능인지 알 수 있는가.
- 흐름도의 끝 상자와 결과 카드가 하나씩 맞는가.
- 근거로 단 줄이 그 문장을 정말 뒷받침하는가 (검사는 줄이 있는지만 본다).

`.src.html` 이 원본이다. 고칠 때는 원본을 고치고 다시 만든다. 두 파일을 함께 둔다.

## 5. 그림과 잇는다

mermaid 그림이 있는 흐름이면 그 `.mmd` 머리말에 한 줄을 더하고 뷰어를 다시 만든다. 그림 제목 아래에 링크가 생긴다.

```
%% 동작 설명: <이름>-설명.html
```

이 페이지는 As-Is 문서다. 코드가 바뀌면 그림과 함께 다시 확인한다. 디렉터리 README 에 기준 커밋을 적는다.
