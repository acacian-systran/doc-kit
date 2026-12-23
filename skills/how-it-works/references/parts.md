# 부품

본문 조각(`*.src.html`)에는 아래 것만 쓴다. `<html>` · CSS · 차례는 `build.py` 가 넣는다.
색 · 글자 크기를 인라인 `style` 로 바꾸지 않는다 — 부족한 것이 있으면 `assets/page.css` 에 더한다.

```html
<title>… 동작 원리</title>
<meta name="description" content="이 페이지가 무엇인지 두세 문장">
<header> h1 · p.lead · dl.cmp </header>
<section id="flow" data-nav="전체 흐름"> … </section>
<section id="s1" data-step data-nav="1 추출"> … </section>   <!-- data-step: 코드 근거 필수 -->
```

## 결과 비교

`src` = 입력, `best` = 지금 설명하는 방식(하나만). 틀린 곳은 `.wrong`.

```html
<dl class="cmp">
<dt class="src">원문</dt><dd class="src">…</dd>
<dt>기존<small>한 줄 부연</small></dt><dd>… <span class="wrong">틀린 곳</span></dd>
<dt class="best">새 방식</dt><dd class="best">…</dd>
</dl>
```

## 흐름도

좌표를 쓰지 않는다. 칸 번호(`col` · `row`, 0부터)만 정하면 폭과 간격은 계산된다.

```html
<script type="application/json" class="flow">
{"alt": "흐름을 한 문장으로",
 "nodes": [
  {"id": "a", "col": 0, "row": 0, "label": "추출", "sub": "작은 글", "items": ["묶음 1", "묶음 2"], "href": "#s1"},
  {"id": "b", "col": 1, "row": 0, "kind": "check", "label": "검사 2개\n통과?"},
  {"id": "c", "col": 2, "row": 0, "kind": "ok", "label": "완료"},
  {"id": "d", "col": 2, "row": 1, "kind": "fail", "label": "실패"}],
 "edges": [["a", "b", "넘어가는 것"], ["b", "c", "예"], ["b", "d", "아니오"]]}
</script>
```

- `kind`: `step`(기본) · `check`(마름모) · `ok` · `part` · `fail`(끝나는 경우). 줄바꿈은 `\n`.
- 선의 넷째 값 `"read"` 는 점선(읽기만).
- 정상 경로를 한 줄(`row` 하나)에 놓고, 갈래는 다른 줄에 둔다. 같은 줄은 옆으로, 같은 칸은 위아래로,
  둘 다 다르면 위 · 아래로 나가 옆에서 들어간다.
- 선이 상자를 지나거나 라벨이 겹치면 만들지 않고 알린다. 갈래의 `row` 나 `col` 을 옮긴다.
- 폭 경고(1240px)가 나오면 라벨을 줄이거나 단계를 합친다.

## 예시 위 표시

```html
<div class="sent">Click <span class="mk" data-k="굵게">Save</span> …</div>      <!-- 위에 이름표 -->
<div class="sent">… <span class="mk bad" data-k="번호 없음">Save</span></div>    <!-- 문제 있는 곳 -->
```

## 통과 · 실패 카드

`data-src` 는 `만든 예시` 또는 `실제 응답` · `실제 로그 2026-12-21` 처럼 `실제` 로 시작한다.

```html
<div class="cases">
<div class="case pass"><h4 data-src="만든 예시">통과</h4><div class="sent">…</div><p class="mute">이유</p></div>
<div class="case fail"><h4 data-src="실제 응답">실패</h4><div class="sent">…</div><p class="mute">무엇이 문제 → 그 결과</p></div>
</div>
```

`pass` 파랑 · `part` 주황 · `fail` 빨강. 방식 둘을 나란히 둘 때도 쓴다(제목을 방식 이름으로).

## 넘겨 보기

검사가 셋 이상일 때. 버튼은 스크립트가 만든다. 칸마다 통과와 실패가 다 있어야 한다. 인쇄하면 모두 펼쳐진다.

```html
<div class="panel walk" data-label="검사 항목">
<div class="step" data-title="회원"><p>무엇을 확인하나 한 문장</p><div class="cases">…</div></div>
</div>
```

## 바뀌는 과정

칸마다 예시 전체를 다시 쓰고, 이번에 바뀐 곳만 `.now`.

```html
<div class="frames"><div><h4>1 · 첫 줄 교체</h4><div class="sent"><b class="now">…</b></div></div> … </div>
```

## 갈래 · 결과 · 한계 · 접는 것 · 용어

```html
<div class="branch"><span>1차 실패 시</span></div>          <!-- class="branch ok" 는 파랑 -->

<div class="res">
<div class="rc ok"><h4>번역 완료</h4><div class="screen">화면에 보이는 것</div><p class="mute">함께 일어나는 일</p></div>
</div>                                                     <!-- rc: ok · part · bad-end · none(시작 안 함) -->

<dl class="lims"><div><dt>이름</dt><dd><p>설명</p></dd></div></dl>

<details><summary>실제로 보내는 문자열</summary><div class="str">…</div></details>
<details class="evidence"><summary>코드 근거</summary><ul><li>무엇: <code>경로/파일.py:12-20</code></li></ul></details>

<span class="term" data-tip="한두 문장 정의">용어</span>
<span class="guess">추론 · 실행 확인 안 함</span>
```

근거의 경로는 `check.py --root` 로 넘기는 폴더 기준이다. 예시에 든 `<` 는 `&lt;` 로 쓴다.
