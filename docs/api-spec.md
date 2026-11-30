# 길잇 API 명세 (가안)

응답 필드명은 `frontend/js/mock/*.json`과 같다. 필드를 바꾸면 mock과 이 문서를 함께 고친다.
DB 스키마는 `db/schema.sql`, 테이블 설명은 `db/README.md`에 있다. API 필드와 DB 컬럼 이름이 다른 곳은 서버가 매핑한다 (아래 "DB 매핑").

## 목록

| 메서드 | 경로 | 설명 | 로그인 | 프론트 함수 (`api.js`) | mock |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/places?q=` | 장소 검색 (카카오 모드 구현) | 불필요 | `searchPlaces` | `places.json` |
| POST | `/api/departure` | 권장 출발시각 계산 (**구현됨**) | 불필요 | 없음 | - |
| GET | `/api/routes?from=&to=&arrive=&buffer=` | 경로 비교: 옵션별 권장 출발시각·소요시간·거리·통행료 (**구현됨**) | 불필요 | `getRoutes` | `routes.json` |
| GET | `/api/routes/graph?from=&to=&arrive=&card=` | 출발시각별 소요시간 (**구현됨**) | 불필요 | `getRouteGraph` | `routeGraph.json` |
| POST | `/api/routes/summary` | AI 경로 요약: 추천 경로·이유 키워드·비교 수치·여유시간 (**구현됨**, 백엔드만) | 불필요 | 없음 (프론트 연결 예정) | 없음 (예정: `routeSummary.json`) |
| POST | `/api/auth/signup` | 이메일 회원가입 (**구현됨**) | 불필요 | `signup` | localStorage |
| POST | `/api/auth/login` | 이메일 로그인 (**구현됨**) | 불필요 | `loginWithEmail` | localStorage |
| POST | `/api/auth/logout` | 로그아웃 (**구현됨**) | 불필요 | `logoutSession` | 호출 안 함 |
| GET | `/api/auth/me` | 내 정보 (**구현됨**) | **필요** | `getSessionUser` | sessionStorage (`gilit:mock:session`) |
| PATCH | `/api/auth/me` | 닉네임 변경 (**구현됨**) | **필요** | `updateNickname` | localStorage (`gilit:mock:users`) |
| GET | `/api/auth/{google\|kakao}/start` | 소셜 로그인 시작, 제공자 화면으로 302 (**구현됨**) | 불필요 | `getSocialLoginUrl` (페이지 이동) | 없음 |
| GET | `/api/auth/{google\|kakao}/callback` | 소셜 로그인 콜백, 프론트로 302 (**구현됨**) | 불필요 | 제공자가 부름 | 없음 |
| GET | `/api/favorites` | 즐겨찾기 목록 (**구현됨**) | **필요** | `getFavorites` | 브라우저 로컬 저장소 (`USE_MOCK=true`) |
| POST | `/api/favorites` | 즐겨찾기 추가 (**구현됨**) | **필요** | `addFavorite` | localStorage |
| PATCH | `/api/favorites?id=` | 즐겨찾기 수정 (**구현됨**) | **필요** | 없음 | - |
| DELETE | `/api/favorites?id=` | 즐겨찾기 삭제 (**구현됨**) | **필요** | `removeFavorite` | localStorage |
| GET | `/api/history?limit=` | 내 검색 기록 (**구현됨**) | **필요** | `getHistory` | `history.json` |
| DELETE | `/api/history?id=` | 검색 기록 카드 한 장 삭제 (**구현됨**) | **필요** | 없음 | - |
| DELETE | `/api/history` | 내 검색 기록 전체 삭제 (**구현됨**) | **필요** | 없음 | - |
| GET | `/api/stats` | 이용 통계 | **필요** | `getStats` | `stats.json` |
| GET | `/api/stats/me?range=week` | 내 이용 통계, 마이페이지 (**구현됨**) | **필요** | `getMyStats` | `api.js` 안의 mock (`USE_MOCK`일 때만, `USE_MOCK_STATS`와 무관) |
| POST | `/api/visit` | 방문 로그 기록 | 불필요 | 없음 | - |
| GET | `/api/config` | 프론트 공개 설정: 카카오 지도 JavaScript 키, GA4 측정 ID (**구현됨**) | 불필요 | `getRuntimeConfig` (`js/runtimeConfig.js`가 한 번만 호출) | 없음 (`USE_MOCK`이면 호출하지 않고 `config.js` 값) |
| GET | `/health` | 서버 상태 확인 (**구현됨**) | 불필요 | - | - |

"프론트 함수 없음"은 서버에 먼저 만들고 프론트에서 나중에 연결할 API다. **구현됨**은 `backend/app/api/`에 있고 `/docs`(Swagger, `ENABLE_DOCS=true`일 때만 열림)에서 시험할 수 있다. 나머지는 가안이다.

**[해민과 합의 필요]** 표시가 붙은 항목은 맨 아래 "해민과 정할 것"에 모아 두었다.

## 공통 형식

- 시각: ISO 8601, 한국 시간 (`2026-11-02T08:50:00+09:00`). DB에도 KST로 저장한다.
- 금액: 원, 거리: km, 시간: 분, 좌표: WGS84 십진수 (`lat`, `lng`)
- `id`: 모든 리소스의 `id`는 **문자열**로 내려준다 (DB의 BIGINT를 `"12"`처럼). 프론트는 `id`를 문자열로 비교하고, 큰 정수의 JS 정밀도 문제도 피한다.
- `from`, `to`: 장소 이름 (`김해시청`)
- `buffer`: 도착 희망 시각보다 일찍 도착하려는 여유 시간(분)
- 요청 본문은 JSON (`Content-Type: application/json`)

### 인증

서버 세션 방식이다. 이메일 로그인(`POST /api/auth/login`)이나 소셜 로그인 콜백이 성공하면 서버가 세션을 만들고 쿠키를 내려준다. 프론트는 토큰을 다루지 않는다.

| 쿠키 | 값 | 속성 |
| --- | --- | --- |
| `gilit_session` | 무작위 토큰 (서버 DB에는 SHA-256 해시만 저장) | `HttpOnly; SameSite=Lax; Path=/; Max-Age=1209600`(14일), `Secure`는 서버 설정 `COOKIE_SECURE`(운영 `true`). `Domain` 없음 |
| `gilit_oauth` | 소셜 로그인 state·PKCE 값 (HMAC 서명, 암호화 아님) | `HttpOnly; SameSite=Lax; Path=/api/auth; Max-Age=600`(10분). 콜백에서 결과와 상관없이 지운다 |

- 세션 만료는 로그인 시각 + 14일 고정이다. 사용해도 늘어나지 않는다.
- 로그인할 때마다 새 토큰을 발급하고, 요청에 실려 온 이전 세션은 지운다 (세션 고정 방지). 다른 기기의 세션은 그대로 둔다.
- 프론트는 같은 출처(`BASE_URL = "/api"`, 개발은 `http://localhost:8000`)로 요청하므로 `fetch`의 기본값(`credentials: "same-origin"`)으로 쿠키가 실린다. 프론트와 API를 다른 출처로 띄우면 쿠키가 실리지 않는다.
- 로그인 상태는 화면을 열 때 `GET /api/auth/me`로 확인한다. 프론트는 사용자 정보를 메모리에만 두고 `localStorage`의 옛 값(`gilit:user`)은 지운다.

"로그인 필요" API는 세션이 없거나 만료되면 **반드시 `401`** "로그인이 필요합니다."를 돌려준다. 프론트는 `401`만 비로그인으로 보고 그 밖의 코드는 오류로 안내한다. 프론트도 해당 화면(`js/guard.js`의 `PROTECTED_PATHS`)을 로그인 모달로 막지만 화면 흐름용일 뿐이므로, 서버가 반드시 직접 검사한다. 서버 코드에서는 의존성 `require_user`(없으면 401)와 `optional_user`(없으면 `None`)를 쓴다 (`backend/app/api/auth.py`).

### 오류

오류 응답 본문은 `{ "message": "..." }`이다. 일부 API는 프론트가 문구를 고를 수 있게 `code`를 함께 보낸다 (닉네임 변경, AI 경로 요약). 프론트는 4xx의 `message`를 그대로 화면에 보여 주고, 5xx와 네트워크 오류는 "잠시 후 다시 시도해 주세요."로 바꾼다. 그래서 4xx `message`는 사용자에게 보여 줄 한국어 문장으로 쓰고, 내부 정보(SQL, 스택)를 넣지 않는다.

| 코드 | 언제 | `message` 예 |
| --- | --- | --- |
| `400` | 입력값 검증 실패 (필수값, 형식, 범위) | 올바른 이메일 형식이 아닙니다. |
| `400` | 요청 본문이 JSON 객체가 아님 (깨진 JSON, UTF-8이 아닌 본문, 배열 등) | 요청 본문은 JSON 객체여야 합니다. |
| `401` | 로그인 필요 API에 세션 없음 | 로그인이 필요합니다. |
| `401` | 이메일 로그인 실패 | 이메일 또는 비밀번호가 올바르지 않습니다. |
| `403` | 상태를 바꾸는 요청(POST·PUT·PATCH·DELETE)의 출처가 허용되지 않음 (아래 "보안 규칙") | 허용되지 않은 출처의 요청입니다. |
| `404` | 리소스가 없거나 내 것이 아님, 없는 경로 | 찾을 수 없습니다. |
| `405` | 허용되지 않은 메서드 | 허용되지 않은 요청 방식입니다. |
| `409` | 이메일 중복 등 충돌 | 이미 가입된 이메일입니다. |
| `422` | 입력은 올바르지만 답을 낼 수 없음 (경로 없음, 제시간 도착 불가) | 경로를 찾을 수 없습니다 |
| `429` | 요청 횟수 제한 초과 (`Retry-After` 헤더에 초) | 요청이 너무 많습니다. 잠시 후 다시 시도해 주세요. |
| `500` | 서버 오류 | 잠시 후 다시 시도해 주세요. |
| `502` | 외부 길찾기 API 오류 (인증, 거부, 연결 실패, 응답 이상) | 길찾기 정보를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요. |
| `503` | 외부 길찾기 API 호출 한도 초과 | 길찾기 API 호출 한도를 초과했습니다. 잠시 후 다시 시도해 주세요. |
| `504` | 외부 길찾기 API 응답 시간 초과 | 길찾기 서버 응답이 늦습니다. 잠시 후 다시 시도해 주세요. |

FastAPI 기본값인 `422` + `detail` 목록은 쓰지 않는다. 입력 검증 실패도 `400` + `message` 하나로 바꿔 보낸다 (`backend/app/api/errors.py`). 5xx의 원인(외부 API 응답 문구, HTTP 코드 등)은 응답에 넣지 않고 서버 로그에만 남긴다.

예외: 소셜 로그인 `start`·`callback`은 브라우저가 페이지째 이동해 오는 주소라 JSON 오류를 보내지 않는다. 어떤 실패든 `/pages/search.html?auth_result=...`로 302 한다 (아래 "소셜 로그인"). 없는 제공자(`/api/auth/naver/start` 등)만 `404` JSON이다.

### CORS

허용 출처는 서버 환경변수 `CORS_ORIGINS`(쉼표 구분)로 정한다. 기본값은 로컬 개발용 `http://localhost:5500`, `http://127.0.0.1:5500`(VS Code Live Server)이다. 세션 쿠키를 보내야 하므로 `allow_credentials`를 켜고, `*`(모든 출처)는 쓸 수 없다. 허용 메서드는 `GET`, `POST`, `PATCH`, `DELETE`, 허용 헤더는 `Content-Type`이다.

다른 사용자의 즐겨찾기처럼 권한이 없는 리소스도 `403` 대신 `404`로 응답해 존재 여부를 드러내지 않는다.

### 보안 규칙

- 모든 쿼리는 파라미터 바인딩(prepared statement)으로 실행한다. 문자열을 이어 붙여 SQL을 만들지 않는다.
- 비밀번호는 bcrypt(cost 12)로 해시해 `users.password_hash`에만 저장한다. 평문 비밀번호를 DB, 로그, 오류 응답에 남기지 않는다. 요청 본문 로깅을 켠다면 `password` 필드를 가린다.
- 횟수 제한: 로그인은 IP별·이메일별 각각 분당 5회, 가입은 IP별 시간당 10회. 넘으면 `429` + `Retry-After`. 서버 프로세스 메모리에 세므로 워커가 하나일 때 정확하다.
- 출처 검사 (CSRF 2차 방어, 1차는 `SameSite=Lax`): `/api/*`의 POST·PUT·PATCH·DELETE는 `Origin`(없으면 `Referer`)의 출처가 같은 호스트이거나 `CORS_ORIGINS`에 있어야 한다. 아니면 `403`. 둘 다 없는 요청(브라우저 밖 클라이언트)은 통과한다. `Content-Type` 검사는 하지 않는다 (프론트의 로그아웃은 본문 없이 보낸다).
- 소셜 로그인 콜백의 인가 코드·state·토큰·쿠키 값은 서버 로그에 남기지 않는다. uvicorn 접근 로그에서도 콜백 쿼리는 `?[REDACTED]`로 가린다.

## 목업 동작

`USE_MOCK = true`이면 `api.js`가 서버 역할 일부를 대신한다. 실제 서버는 아래 값을 직접 계산해서 돌려준다.

- 경로: `arriveTime`은 `arrive - buffer`, `departTime`은 `arriveTime - durationMin`
- 그래프: 예시 `js/mock/routeGraph.json`을 쓴다 (`routeId`는 예시 카드 `route-1/2/3`). 실제 서버는 `card`의 id를 `routeId`로 돌려준다 (아래 `GET /api/routes/graph`)
- 기록·통계: 가장 최근 날짜가 오늘이 되도록 날짜를 옮긴다
- 장소 검색: 앞뒤 공백을 제거한 `q`가 `name` 또는 `address`에 포함된 항목을 돌려준다
- 회원가입·로그인: 계정을 `localStorage`의 `gilit:mock:users`에 저장한다. 비밀번호는 평문이 아닌 SHA-256 값으로 두지만, 브라우저 안의 흉내일 뿐이다. 서버는 bcrypt를 쓴다. 로그인 상태는 탭의 `sessionStorage`(`gilit:mock:session`)에만 둔다.
- 소셜 로그인: 프론트 mock은 없다. 서버 없이 시험하려면 서버를 `AUTH_STORE=memory OAUTH_MOCK=1`로 띄운다 (외부 호출 없이 `start`가 곧바로 콜백으로 이동한다. Google은 `mock.google@example.com`, 카카오는 이메일 없는 고정 프로필).

## 길찾기 (로그인 불필요)

### GET /api/places?q=

백엔드가 카카오 로컬 키워드 검색을 중계한다. 키워드 결과가 없으면 주소 검색을 시도한다. REST 키는 서버에서만 관리한다.

요청: `GET /api/places?q=김해시청`

`q`는 장소명 또는 주소 검색어다. 프론트는 앞뒤 공백을 제거해 전달한다. 응답은 장소명(`name`)과 주소(`address`)를 포함한 배열이며, 결과가 없으면 빈 배열이다. 목업은 제공된 예시 장소 범위 안에서 이름·주소 부분 일치로 검색한다. 실제 검색은 기존 `/api/places` 계약을 사용하며 백엔드 구현은 별도 범위다.

```json
[
  { "id": "place-1", "name": "김해시청", "address": "경상남도 김해시", "lat": 35.2285, "lng": 128.8894 }
]
```

### POST /api/departure (구현됨)

로그인: 불필요. 구현: `backend/app/api/departure.py`, 엔진: `backend/app/departure/`

장소 검색 결과의 좌표로 권장 출발시각 하나를 계산한다. 목표 도착시각(`arrive_at - buffer_min`)까지 도착하는 가장 늦은 출발시각을 분 단위로 찾는다. 경로 목록·통행료·경로선은 돌려주지 않는다 (그건 아래 `GET /api/routes`). 추천 경로 기준이며, `GET /api/routes`의 `recommend` 카드와 같은 카카오 조회 캐시를 쓴다.

**[해민과 합의 필요]** 이 API는 요청·응답 필드를 snake_case로 쓴다. 다른 API와 프론트는 camelCase(`departTime`)다. 아래 "해민과 정할 것" 참고.

요청:

```json
{
  "origin": { "name": "김해시청", "lat": 35.2285, "lng": 128.8894 },
  "destination": { "name": "동의대학교", "lat": 35.1441, "lng": 129.0336 },
  "arrive_at": "2026-11-06T09:00:00+09:00",
  "buffer_min": 10,
  "travel_mode": "car"
}
```

| 필드 | 필수 | 규칙 | 오류 `message` (400) |
| --- | --- | --- | --- |
| `origin`, `destination` | 예 | `name`, `lat`, `lng`가 있는 객체 | 출발지가 필요합니다. / 출발지는 name, lat, lng가 있는 객체여야 합니다. |
| `*.name` | 예 | 앞뒤 공백 제거 후 1~100자 | 출발지 장소 이름은 1~100자로 입력해 주세요. |
| `*.lat` | 예 | -90 ~ 90 | 출발지 위도는 -90~90 사이의 숫자여야 합니다. |
| `*.lng` | 예 | -180 ~ 180 | 목적지 경도는 -180~180 사이의 숫자여야 합니다. |
| `arrive_at` | 예 | ISO 8601 문자열. 시간대가 없으면 한국 시간으로 본다. 지금보다 미래 | 도착 희망 시각은 ISO 8601 형식이어야 합니다 (예: 2026-11-06T09:00:00+09:00). / 도착 희망 시각이 이미 지났습니다. |
| `buffer_min` | 아니오 (기본 0) | `0`, `5`, `10`, `15` 중 하나인 정수 (`"10"`, `true`는 거부) | 여유시간은 0, 5, 10, 15분 중 하나여야 합니다. |
| `travel_mode` | 아니오 (기본 `car`) | `car` 또는 `transit`. 카카오 데이터는 `car`만 된다 | 이동수단은 car 또는 transit이어야 합니다. |

응답: `200`

```json
{
  "recommended_depart_at": "2026-11-06T08:19:00+09:00",
  "duration_min": 31,
  "expected_arrive_at": "2026-11-06T08:49:25+09:00",
  "desired_arrive_at": "2026-11-06T09:00:00+09:00",
  "buffer_min": 10,
  "buffer_applied": true,
  "converged": true,
  "api_calls": 4,
  "data_source": "kakao"
}
```

| 필드 | 설명 |
| --- | --- |
| `recommended_depart_at` | 권장 출발시각 (한국 시간, 분 단위) |
| `duration_min` | 권장 출발시각에 출발했을 때의 예상 소요시간(분, 올림) |
| `expected_arrive_at` | 권장 출발시각에 출발했을 때의 예상 도착시각 (초 단위) |
| `desired_arrive_at` | 요청한 도착 희망 시각 (한국 시간으로 바꿔 돌려준다) |
| `buffer_min` | 요청한 여유시간 |
| `buffer_applied` | 여유시간을 반영했는지. 요청이 0분이거나, 지금 출발해도 여유를 둘 수 없으면 `false` (이때는 여유 없이 계산한 결과다) |
| `converged` | `false`면 조회 한도(`DEPARTURE_MAX_CALLS`, 기본 8회)에 걸려 확인된 시각 중 가장 늦은 것을 돌려준 것이다. 실제 답보다 이르거나 같으므로 늦지 않는다 |
| `api_calls` | 이번 계산의 소요시간 조회 횟수. 서버 캐시 적중도 센다 |
| `data_source` | `mock`(가짜 데이터) 또는 `kakao`(카카오모빌리티 미래 운행 정보). 서버 환경변수 `ROUTE_PROVIDER` |

오류:

| 코드 | 언제 | `message` |
| --- | --- | --- |
| `400` | 위 표의 입력 오류 | 표 참고 |
| `400` | 도착 희망 시각이 지남 | 도착 희망 시각이 이미 지났습니다. |
| `400` | `transit`인데 데이터 출처가 카카오 | 대중교통은 아직 지원하지 않습니다. |
| `422` | 지금(또는 탐색 구간 6시간) 안에 출발해도 늦음 | 지금 출발해도 도착 희망 시각까지 도착할 수 없습니다. |
| `422` | 경로 없음 (출발지·도착지가 5m 이내, 주변 도로 없음 등) | 경로를 찾을 수 없습니다: (카카오 안내 문구) (result_code=104) |
| `422` | 조회 한도 안에서 제시간 도착 시각을 하나도 확인하지 못함 | 출발시각을 계산하지 못했습니다. 잠시 후 다시 시도해 주세요. |
| `502` | 카카오 인증 실패, 요청 거부, 연결 실패, 응답 형식 이상 | 길찾기 정보를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요. |
| `503` | 카카오 호출 한도 초과 | 길찾기 API 호출 한도를 초과했습니다. 잠시 후 다시 시도해 주세요. |
| `504` | 카카오 응답 시간 초과 (10초) | 길찾기 서버 응답이 늦습니다. 잠시 후 다시 시도해 주세요. |

서버 동작:

- 카카오 어댑터는 서버를 띄울 때 하나만 만들어 모든 요청이 함께 쓴다. 응답은 캐시하지 않는다 (카카오 약관). 같은 조회도 매번 카카오를 부른다.
- 카카오 일일 쿼터는 5,000건이다. 요청 하나당 최대 8회라 하루 약 625회 계산까지 된다.
- 이 API는 `search_history`에 저장하지 않는다. 검색 기록은 `GET /api/routes`가 성공했을 때 서버가 저장한다 (아래 "검색 기록").

### GET /health (구현됨)

로그인: 불필요. 배포·로드밸런서 확인용이고 외부 API를 부르지 않는다.

응답: `200` `{ "status": "ok" }`

### GET /api/config (구현됨, 프론트 공개 설정)

로그인: 불필요. 출처 검사 대상 아님(GET). 응답 헤더 `Cache-Control: no-store`.
`frontend/js/config.js`는 키를 넣은 채 커밋하지 않으므로, 운영에서는 서버 환경변수의 공개 값을 이 API로 받는다.

응답: `200`

```json
{ "kakaoJsKey": "카카오 지도 JavaScript 키", "ga4MeasurementId": "G-XXXXXXXXXX" }
```

| 필드 | 환경변수 | 설명 |
| --- | --- | --- |
| `kakaoJsKey` | `KAKAO_JS_KEY` | 카카오 지도 SDK용 JavaScript 키. 미설정이면 `""` → 프론트는 SDK를 부르지 않고 좌표 미리보기 |
| `ga4MeasurementId` | `GA4_MEASUREMENT_ID` | GA4 웹 스트림 측정 ID. `^G-[A-Z0-9]+$`가 아니면(미설정 포함) `""` → 프론트는 gtag를 불러오지 않는다. 형식 오류는 서버 시작 시 값 없이 이름만 경고 로그 |

규칙:

- **이 두 필드 외에는 아무것도 내려 주지 않는다.** 응답은 `PublicConfigResponse`에 명시한 필드만 만든다(화이트리스트). `Settings`를 통째로 직렬화하거나 dict로 바꾸지 않는다. `KAKAO_REST_API_KEY`, 로그인 시크릿, `SECRET_KEY`, `DB_*`, `GEMINI_*`, GA 서비스 계정(`GA4_PROPERTY_ID`, `GOOGLE_APPLICATION_CREDENTIALS`)은 절대 넣지 않는다. 필드를 늘리려면 브라우저에 공개돼도 되는 값인지 먼저 확인하고 `backend/tests/test_config_api.py`를 함께 고친다.
- 값은 서버 로그에 남기지 않는다.
- 두 값 모두 브라우저에 노출되는 값이다. 카카오 지도 키는 카카오 개발자 콘솔에서 사이트 도메인을 제한해 둔다.

프론트(`js/runtimeConfig.js`): 페이지당 한 번만 부른다(모듈 수준 Promise). 값마다 서버 값이 있으면 그 값을, 비어 있으면 `config.js`의 `KAKAO_JS_KEY`·`GA4_MEASUREMENT_ID`를 쓴다(로컬 개발용). 실패·5초 시간 초과·형식 오류는 예외 없이 빈 값으로 처리한다. 지도(`components/map.js`)와 GA(`analytics.js`)가 같은 결과를 쓴다.

### GET /api/routes (구현됨, 경로 비교 F5)

로그인: 불필요. 구현: `backend/app/api/routes.py`(API), `backend/app/routing.py`의 `compare_routes`(비교 서비스), 엔진: `backend/app/departure/`

경로 옵션마다 출발시각 역산 엔진을 돌려, 옵션별 권장 출발시각·예상 도착시각·소요시간·거리·통행료·경로선을 카드 배열로 돌려준다. 필드는 camelCase다 (프론트 `getRoutes`, `js/mock/routes.json`).

요청:

```
GET /api/routes?from=김해시청&to=동의대학교&arrive=2026-11-13T09:00:00%2B09:00&buffer=10
               &fromLat=35.2285&fromLng=128.8894&toLat=35.1441&toLng=129.0336
```

| 파라미터 | 필수 | 규칙 | 오류 `message` (400) |
| --- | --- | --- | --- |
| `from`, `to` | 예 | 앞뒤 공백 제거 후 1~100자, 서로 달라야 한다 | 출발지가 필요합니다. / 출발지는 1~100자로 입력해 주세요. / 출발지와 다른 목적지를 입력해 주세요. |
| `arrive` | 예 | ISO 8601. 시간대가 없으면 한국 시간. `+`는 `%2B`로 보낸다. 지금보다 미래 | 도착 희망 시각은 ISO 8601 형식이어야 합니다 (예: 2026-11-06T09:00:00+09:00). / 도착 희망 시각이 이미 지났습니다. |
| `buffer` | 아니오 (기본 0) | `0`, `5`, `10`, `15` | 여유시간은 0, 5, 10, 15분 중 하나여야 합니다. |
| `fromLat`, `fromLng` | 아니오 | 함께 보낸다. 위도 -90~90, 경도 -180~180, NaN 불가 | 출발지 위도와 경도를 함께 보내 주세요. / 출발지 위도는 -90~90 사이의 숫자여야 합니다. |
| `toLat`, `toLng` | 아니오 | 위와 같다 | 목적지 위도와 경도를 함께 보내 주세요. / 목적지 경도는 -180~180 사이의 숫자여야 합니다. |

좌표가 있으면 그 좌표를 쓴다. 좌표가 없으면(좌표가 생기기 전의 공유 링크) 서버가 장소 검색으로 이름을 하나의 장소로 확정한다. 확정하지 못하면 422다.

응답: `200` 카드 배열. 카드 순서는 서버 설정 `ROUTE_COMPARE_OPTIONS` 순서(기본 추천, 최단시간, 최단거리, 무료도로)이고 **1~4개**다.

```json
[
  {
    "id": "recommend",
    "options": ["recommend", "time"],
    "label": "추천",
    "name": "남해고속도로(순천-부산) 경유",
    "departTime": "2026-11-13T08:19:00+09:00",
    "arriveTime": "2026-11-13T08:49:10+09:00",
    "durationMin": 31,
    "distanceKm": 21.97,
    "toll": 1300,
    "fuel": null,
    "bufferApplied": true,
    "converged": true,
    "dataSource": "kakao",
    "path": [
      { "lat": 35.2285, "lng": 128.8894 },
      { "lat": 35.1441, "lng": 129.0336 }
    ],
    "aiSummary": { "title": "추천 경로", "text": "소요시간·거리·통행료·경로선은 같은 상세 길찾기 응답 기준입니다." }
  }
]
```

위 값은 2026-11-12에 실제 카카오로 조회한 첫 카드다. `path`는 실제로 수백 개 좌표이고 여기서는 줄였다.

| 필드 | 설명 |
| --- | --- |
| `id` | 카드를 만든 경로 옵션: `recommend`(추천), `time`(최단시간), `distance`(최단거리), `free`(무료도로) |
| `options` | 이 카드에 합쳐진 옵션. 같은 길로 확인된 옵션은 앞 카드에 합친다 (예: 추천과 최단시간이 같은 길이면 `["recommend", "time"]`, 이때 `time` 카드는 따로 없다) |
| `label` | `id`의 이름: 추천, 최단시간, 최단거리, 무료도로 |
| `name` | 경로에서 가장 긴 도로 이름 + " 경유". 도로 이름이 없으면 `label` |
| `departTime` | 권장 출발시각 (한국 시간, 분 단위) |
| `arriveTime` | 예상 도착시각 = `departTime` + 상세 경로 소요시간 (초 단위) |
| `durationMin` | 예상 소요시간(분, 올림) |
| `distanceKm` | 거리(km) |
| `toll` | 통행료(원). 카카오가 주지 않으면 `null` (화면은 "미제공") |
| `fuel` | 예상 유류비. 아직 제공하지 않아 항상 `null` |
| `bufferApplied` | 여유시간을 반영했는지. 요청이 0분이거나 지금 출발해도 여유를 둘 수 없으면 `false` (여유 없이 계산한 결과) |
| `converged` | `false`면 조회 한도에 걸려 확인된 시각 중 가장 늦은 것을 돌려준 것. 실제 답보다 이르거나 같아서 늦지 않는다 |
| `dataSource` | `kakao` 또는 `mock` (서버 `ROUTE_PROVIDER`) |
| `path` | 지도에 그릴 경로 좌표 `[{lat, lng}]`. 두 개 이상 |
| `aiSummary` | 화면 호환용 고정 안내 `{title, text}`. AI 요약은 별도 API `POST /api/routes/summary`로 받는다 (아래) |

`durationMin`, `distanceKm`, `toll`, `path`, `name`, `arriveTime`은 모두 **같은 상세 경로 응답 하나**에서 나온다. 다른 옵션이나 다른 출발시각의 값을 섞지 않는다.

오류:

| 코드 | 언제 | `message` |
| --- | --- | --- |
| `400` | 위 표의 입력 오류, 지난 도착 희망 시각 | 표 참고 |
| `422` | 이름만 온 장소를 하나로 확정하지 못함 (mock 모드는 장소 검색이 없어 항상 이 경우) | 장소를 하나로 확인할 수 없어요. 정확한 장소명이나 주소로 다시 검색해 주세요. |
| `422` | 모든 옵션이 실패 (첫 옵션의 오류를 돌려준다) | 지금 출발해도 도착 희망 시각까지 도착할 수 없습니다. / 해당 조건으로 자동차 경로를 찾을 수 없습니다. 등 |
| `502` | 카카오 인증 실패, 요청 거부, 연결 실패, 응답 형식 이상 | 길찾기 정보를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요. |
| `503` | 카카오 호출 한도 초과 | 길찾기 API 호출 한도를 초과했습니다. 잠시 후 다시 시도해 주세요. |
| `504` | 카카오 응답 시간 초과 | 길찾기 서버 응답이 늦습니다. 잠시 후 다시 시도해 주세요. |

일부 옵션만 실패하면(경로 없음, 제시간 도착 불가, 무료도로인데 통행료가 있음) **그 카드만 빼고 200**을 돌려준다. 빠진 옵션과 이유는 응답에 넣지 않고 서버 로그(`app.api` 로거)에만 남긴다. 통행료 없는 길이 없는 경우는 INFO, 그 밖은 WARNING이다. 공급자 오류(5xx)는 남은 옵션을 부르지 않고 바로 돌려준다. 실제 조회가 실패해도 예시 경로로 대체하지 않는다.

서버 동작:

- 옵션마다 역산 엔진이 요약 조회(`summary=true`, 경로 좌표 없음)로 출발시각을 찾고(옵션당 최대 `ROUTE_COMPARE_MAX_CALLS`, 기본 6회), 확정된 출발시각에 상세 경로(`road_details=true`)를 한 번 받아 카드를 만든다.
- 중복: 엔진의 첫 조회(같은 출발시각의 소요시간·거리·통행료)가 이미 만든 카드와 같으면 탐색을 멈추고 상세 좌표 1회로 같은 길인지 확인한다. 같으면 앞 카드의 `options`에 합친다. 첫 조회는 달라도 상세 좌표가 같으면 역시 합친다.
- 무료도로(`free`)는 카카오 `avoid=toll`이다. 결과에 통행료가 있으면 카드에서 뺀다.
- 상세 경로의 소요시간이 요약과 다르면 상세 값 기준으로 출발시각을 앞당긴다 (늦게 안내하지 않는다). 더 짧으면 그대로 둔다.
- 요청당 카카오 호출: 옵션마다 요약 최대 6회 + 상세 1~2회, 최악 32회. 2026-11-12 실측(김해시청 → 동의대학교, 다음 날 09:00, 여유 10분)은 카드 3개(추천·최단시간이 합쳐짐), **18회**였다. 일일 쿼터 5,000건이면 하루 약 270회 비교다.
- 캐시: 응답은 캐시하지 않는다. 카카오모빌리티 약관상 길찾기 응답은 임시로도 캐시·저장할 수 없어, 같은 조건을 다시 보내도 매번 카카오를 부른다. 응답에는 `Cache-Control: no-store`가 붙는다.

mock 모드 (`ROUTE_PROVIDER=mock`):

- 카카오 없이 동작한다. `dataSource`는 `mock`이고, 옵션마다 거리·속도·혼잡·통행료를 다르게 둔 가짜 데이터(`MockRouteProvider`)로 카드 4개를 만든다. 경로선은 출발지와 목적지를 잇는 가짜 곡선이고, `name`은 "가상 고속도로 경유"처럼 나온다. 실제 교통 정보와 무관하다.
- mock 모드에는 장소 검색이 없으므로 **좌표 파라미터가 필요하다**. 이름만 오면 422다. `GET /api/places`는 mock 모드에서 502다.
- 프론트 `USE_MOCK_ROUTES=true`일 때는 서버를 부르지 않고 `js/mock/routes.json`을 쓴다. 이 둘은 다른 mock이다.

### GET /api/routes/graph (구현됨, 소요시간 그래프 SFR-006)

로그인: 불필요. 구현: `backend/app/api/routes.py`(API), `backend/app/route_graph.py`(슬롯 조회 서비스). 검색 기록은 남기지 않는다.

`GET /api/routes`로 받은 카드마다, 권장 출발시각 앞뒤 슬롯에 출발했을 때의 소요시간을 돌려준다. 프론트(`getRouteGraph`)는 `/api/routes` 응답을 받은 뒤 검색 하나에 한 번 부른다. 카드를 바꿔도 다시 부르지 않는다.

요청:

```
GET /api/routes/graph?from=김해시청&to=동의대학교&arrive=2026-11-13T09:00:00%2B09:00
                     &fromLat=35.2285&fromLng=128.8894&toLat=35.1441&toLng=129.0336
                     &card=recommend%402026-11-13T08:19:00%2B09:00&card=distance%402026-11-13T08:12:00%2B09:00
```

| 파라미터 | 필수 | 규칙 | 오류 `message` (400) |
| --- | --- | --- | --- |
| `from`, `to`, `arrive`, 좌표 4개 | | `GET /api/routes`와 같다 (좌표는 위도·경도를 함께, 지난 `arrive`는 400) | 위 `GET /api/routes` 표 참고 |
| `card` | 예, **1~4개 반복** | `<경로 id>@<권장 출발시각>`. `/api/routes` 카드의 `id`와 `departTime`을 그대로 잇는다. 마지막 `@`를 기준으로 나눈다 | card는 1~4개 보내 주세요. / card는 <경로 id>@<출발시각> 형식이어야 합니다 (…). |
| └ id | | 서버 `ROUTE_COMPARE_OPTIONS`의 옵션 키(기본 `recommend`, `time`, `distance`, `free`). 같은 id가 두 번 오면 거절 | card의 경로 id는 recommend, time, distance, free 중 하나여야 합니다. / 같은 경로 id의 card가 두 번 있습니다. |
| └ 출발시각 | | 시간대가 있는 ISO 8601(`+`는 `%2B`, `Z` 가능). `arrive` 전 24시간 안(`arrive − 24시간 ≤ 시각 < arrive`). **지난 시각도 거절하지 않는다** (지난 슬롯만 뺀다) | card의 출발시각은 시간대가 있는 ISO 8601 형식이어야 합니다 (…). / card의 출발시각은 도착 희망 시각 전 24시간 안이어야 합니다. |
| `buffer` | 아니오 | 받지만 **쓰지 않는다**. 어떤 값이어도 오류가 아니다 (프론트가 검색 조건을 그대로 보낸다) | - |

좌표가 없으면 `/api/routes`처럼 장소 검색으로 이름을 확정한다 (못 하면 422).

응답: `200`, 감싸지 않은 **배열**. 순서는 요청한 `card` 순서다.

```json
[
  {
    "routeId": "recommend",
    "points": [
      { "departTime": "2026-11-13T07:34:00+09:00", "durationMin": 29 },
      { "departTime": "2026-11-13T07:49:00+09:00", "durationMin": 30 },
      { "departTime": "2026-11-13T08:04:00+09:00", "durationMin": 31 },
      { "departTime": "2026-11-13T08:19:00+09:00", "durationMin": 31 },
      { "departTime": "2026-11-13T08:34:00+09:00", "durationMin": 30 },
      { "departTime": "2026-11-13T08:49:00+09:00", "durationMin": 28 },
      { "departTime": "2026-11-13T09:04:00+09:00", "durationMin": 27 }
    ]
  }
]
```

위 숫자는 형식 설명용 예시다. 실제 교통 예측이 아니다.

| 필드 | 설명 |
| --- | --- |
| `routeId` | 요청한 `card`의 id 그대로 (= 같은 검색의 `/api/routes` 카드 `id`, 합쳐진 카드는 그 카드의 `id`) |
| `points[].departTime` | 슬롯 출발시각. 한국 시간 `+09:00`, 분 단위. 시간순 |
| `points[].durationMin` | 그 시각에 출발했을 때의 예상 소요시간(분, 올림, 0 이상). 요약 조회(`summary=true`) 값이라 카드의 `durationMin`(상세 조회)과 1분쯤 다를 수 있다 |

슬롯:

- 카드 출발시각(분 단위 내림) 기준 **15분 간격, −45분 ~ +45분, 카드당 7개** (`GRAPH_SLOTS_BEFORE`·`GRAPH_SLOTS_AFTER`·`GRAPH_SLOT_INTERVAL_MIN`).
- **지금 이전 슬롯은 뺀다.** 모든 슬롯이 지났으면 `[]`.
- **`arrive` 이후(`arrive` 이상) 슬롯도 뺀다.** 뺀 슬롯은 호출 수·일일 예산·13개 상한에 세지 않고, 슬롯이 모두 빠진 카드는 응답 항목에서 뺀다.
- 요청 하나의 슬롯 조회는 **최대 13개**다. 넘으면 권장 출발시각에 가까운 슬롯부터 카드를 번갈아 고른다. 그래서 모든 카드에 권장 출발시각과 ±15분 점이 남고, 카드 2개면 두 번째 카드의 +45분, 카드 4개면 카드당 3~4개가 된다.
- 한 요청 안에서 같은 (출발지, 목적지, 분, 경로 옵션) 조회가 겹치면 한 번만 부른다. 지금은 카드 id와 옵션이 1:1이라 겹치지 않는다.

부분 실패와 오류:

- 일부 슬롯이 실패하면 **그 점만**, 한 카드의 점이 하나도 없으면 **그 항목만** 빼고 `200`이다. 이유는 서버 로그(`app.route_graph`, 장소 정보 없이 개수와 오류 종류)에만 남긴다.
- 조회할 슬롯이 있었는데 점이 하나도 없을 때만 오류다. 우선순위: 호출 한도 → `503`, 시간 초과 → `504`, 그 밖에는 첫 실패를 기존 매핑으로 (`502` 공급자 오류, `422` 경로 없음).

| 코드 | 언제 | `message` |
| --- | --- | --- |
| `400` | 위 표의 입력 오류, 지난 도착 희망 시각 | 표 참고 |
| `422` | 장소를 확정하지 못함, 모든 슬롯에서 경로 없음 | 장소를 하나로 확인할 수 없어요. … / 해당 조건으로 자동차 경로를 찾을 수 없습니다. 등 |
| `502` | 모든 슬롯이 카카오 인증 실패·요청 거부·연결 실패 | 길찾기 정보를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요. |
| `503` | 카카오 호출 한도 초과 | 길찾기 API 호출 한도를 초과했습니다. 잠시 후 다시 시도해 주세요. |
| `503` | 그래프 일일 호출 예산 소진 (카카오를 부르지 않는다. 장소 검색 포함) | 오늘 소요시간 그래프 조회 한도를 모두 사용했습니다. 내일 다시 시도해 주세요. |
| `504` | 모든 슬롯이 카카오 응답 시간 초과 | 길찾기 서버 응답이 늦습니다. 잠시 후 다시 시도해 주세요. |
| `504` | 서버 시간 예산 안에 점을 하나도 받지 못함 | 소요시간 그래프를 제시간에 계산하지 못했습니다. 잠시 후 다시 시도해 주세요. |

서버 동작:

- **캐시하지 않는다.** 카카오모빌리티 약관상 길찾기 응답은 임시로도 캐시할 수 없다. 그래서 그래프는 응답을 저장하지 않는다 (같은 요청도 매번 조회). `/api/routes`·`/api/departure`도 마찬가지로 캐시하지 않는다. 응답에는 `Cache-Control: no-store`가 붙는다.
- 동시 조회: 슬롯은 작업 스레드 `GRAPH_MAX_WORKERS`(기본 4)개로 동시에 조회한다. 작업 스레드는 프로세스에 하나의 풀로 두고 모든 그래프 요청이 함께 쓴다. 카카오 HTTP 세션은 작업 스레드마다 따로 쓴다 (`requests.Session`은 스레드 안전을 보장하지 않는다).
- 시간 예산: 요청 하나에 `GRAPH_TIME_BUDGET_SEC`(기본 8초, 프론트 제한 10초). 넘으면 그때까지 받은 점만 돌려주고 남은 조회는 시작하지 않는다. 이미 시작한 조회는 카카오 제한 시간(10초)까지 뒤에서 끝나고 결과는 버린다.
- 일일 예산: 그래프 전용 카카오 호출 `GRAPH_DAILY_CALL_BUDGET`(기본 1,500회/일, KST 날짜가 바뀌면 0부터). 실제로 부른 조회만 센다 (합쳐진 조회·건너뛴 슬롯은 세지 않는다). 다 쓰면 카카오를 부르지 않고 `503`. 프로세스 메모리에 세므로 워커가 하나일 때 정확하고, 재시작하면 0부터다. 카카오 일일 쿼터(5,000건)는 `/api/routes`와 함께 쓴다.
- 요청당 카카오 호출: 슬롯 최대 13회 (+ 좌표가 없으면 장소 검색). 1,500회면 하루 약 115~215회 그래프다.
- mock 모드(`ROUTE_PROVIDER=mock`)도 같은 규칙으로 가짜 소요시간을 돌려준다 (좌표 필요).

열린 문제:

- 프론트는 아직 `card`를 보내지 않는다 (`frontend/js/graphData.js`). `card`가 없으면 이 API는 `400`을 주므로, 프론트가 `card`를 보내기 전까지 그래프는 "불러오지 못했습니다"로 표시된다 (로컬 예시 그래프는 `404`일 때만 나온다).

### POST /api/routes/summary (구현됨, AI 경로 요약)

로그인: 불필요. 구현: `backend/app/api/summary.py`(API), `backend/app/ai_summary/`(Gemini 클라이언트·검증·서버 계산). 검색 기록은 남기지 않는다.

`GET /api/routes`로 받은 카드 값을 보내면 추천 경로와 짧은 요약, 화면에 그릴 비교 수치를 돌려준다. 프론트는 `/api/routes` 응답을 받은 직후 검색 하나에 한 번 부른다 (그래프 요청과 병렬로). 카드를 바꿔도 다시 부르지 않는다.

**역할 나누기**: Gemini는 `recommendedRouteId`(입력 카드 id 중 하나), `headline`, `keywords`만 만든다. `slackMin`, `comparison`, `recommendedDepartTime`, `bufferMin`, `label`은 서버가 요청 카드 값으로 계산해 덮어쓴다. 그래서 화면의 게이지·막대 숫자는 Gemini가 틀려도 틀리지 않는다.

POST인 이유: 입력을 URL 쿼리에 싣지 않아 접근 로그에 남지 않는다. POST라서 출처 검사(위 "보안 규칙")가 적용된다.

요청:

```json
{
  "arrive": "2026-11-21T09:00:00+09:00",
  "buffer": 10,
  "routes": [
    { "id": "recommend", "departTime": "2026-11-21T08:12:00+09:00", "arriveTime": "2026-11-21T08:50:00+09:00",
      "durationMin": 38, "distanceKm": 31.2, "toll": 1500 },
    { "id": "free", "departTime": "2026-11-21T08:02:00+09:00", "arriveTime": "2026-11-21T08:49:00+09:00",
      "durationMin": 47, "distanceKm": 29.8, "toll": 0 }
  ]
}
```

| 필드 | 필수 | 규칙 | 오류 (400) |
| --- | --- | --- | --- |
| `arrive` | 예 | 도착 희망 시각. **시간대가 있는** ISO 8601 문자열 (`/api/routes`와 달리 시간대 없는 값은 거절) | `message`만 |
| `buffer` | 아니오 (기본 0) | 정수 0, 5, 10, 15 | `message`만 |
| `routes` | 예, **1~4개** | `/api/routes` 카드를 화면 순서대로. 아래 필드 말고는 무시한다 (`name`, `path` 등은 보내지 않아도 되고, 보내도 Gemini에 가지 않는다) | `routes_count` |
| └ `id` | 예 | `recommend`, `time`, `distance`, `free` 중 하나. 요청 안에서 중복 불가 | `route_id`, `route_duplicate` |
| └ `departTime` | 예 | 시간대 있는 ISO 8601. `arrive − 24시간 ≤ departTime < arrive`. **지금보다 과거면 거절** | `depart_range`, `depart_passed` |
| └ `arriveTime` | 예 | 시간대 있는 ISO 8601. `departTime ≤ arriveTime ≤ arrive + 24시간` | `arrive_range` |
| └ `durationMin` | 예 | 정수 0~1440 | `message`만 |
| └ `distanceKm` | 예 | 숫자 0~2000 | `message`만 |
| └ `toll` | 아니오 | 정수 0 이상 또는 `null` | `message`만 |

오류 형식: 여러 값을 함께 보는 규칙(표의 `code`가 있는 칸)은 `400 { "message": "...", "code": "..." }`이다. 형식 오류(타입, 범위, 시간대 없음)는 다른 API와 같은 `400 { "message": "..." }`이다. 프론트는 `message`를 그대로 보여 주면 된다. `depart_passed`면 "경로를 다시 검색해 주세요" 흐름으로 안내한다.

| `code` | `message` |
| --- | --- |
| `routes_count` | routes는 1~4개 보내 주세요. |
| `route_id` | routes의 id는 recommend, time, distance, free 중 하나여야 합니다. |
| `route_duplicate` | 같은 id의 경로가 두 번 있습니다. |
| `depart_range` | 경로의 출발시각은 도착 희망 시각 전 24시간 안이어야 합니다. |
| `arrive_range` | 경로의 도착시각은 출발시각 이후, 도착 희망 시각 뒤 24시간 안이어야 합니다. |
| `depart_passed` | 출발시각이 이미 지난 경로가 있습니다. 경로를 다시 검색해 주세요. |

응답: `200`, 객체. Gemini가 실패해도 **항상 200**이다 (`source`로 구분).

```json
{
  "source": "gemini",
  "recommendedRouteId": "recommend",
  "recommendedDepartTime": "2026-11-21T08:12:00+09:00",
  "headline": "통행료가 있지만 가장 빨리 도착하는 길이에요",
  "keywords": ["최단 소요", "여유 확보"],
  "slackMin": 10,
  "bufferMin": 10,
  "comparison": [
    { "routeId": "recommend", "label": "추천", "durationMin": 38, "slackMin": 10, "toll": 1500, "departTime": "2026-11-21T08:12:00+09:00" },
    { "routeId": "free", "label": "무료도로", "durationMin": 47, "slackMin": 11, "toll": 0, "departTime": "2026-11-21T08:02:00+09:00" }
  ]
}
```

위 숫자와 문구는 형식 설명용 예시다.

| 필드 | 설명 |
| --- | --- |
| `source` | `gemini`: AI가 고르고 문구를 만듦. `rule`: Gemini를 쓰지 못해 서버 규칙으로 고름 (화면에 "AI 요약을 불러오지 못해 기본 비교를 표시합니다" 같은 안내) |
| `recommendedRouteId` | 추천 카드 `id`. 항상 요청 `routes`의 id 중 하나 |
| `recommendedDepartTime` | 추천 카드의 `departTime` (`+09:00`) |
| `headline` | 한 줄 요약, 1~40자. 숫자가 없다 (숫자가 있으면 `rule`). `rule`이면 "추천 경로를 기준으로 안내해요" 같은 고정 문장 |
| `keywords` | 이유 키워드 0~3개, 각 1~12자. `rule`이면 `[]` |
| `slackMin` | 추천 카드의 도착 여유(분) = `arrive − arriveTime`, 내림. 늦으면 음수 |
| `bufferMin` | 요청한 `buffer` |
| `comparison[]` | 요청 카드마다 `{routeId, label, durationMin, slackMin, toll, departTime}`, **요청 순서**. `label`은 서버 옵션 이름(추천·최단시간·최단거리·무료도로) |

`rule` 추천: `id`가 `recommend`인 카드, 없으면 `departTime`이 가장 늦은 카드 (같으면 앞 카드).

`rule`이 되는 경우: `GEMINI_API_KEY`나 `GEMINI_MODEL` 없음, 제한 시간(`AI_SUMMARY_TIMEOUT_SEC`, 기본 6초) 초과, 연결 실패, HTTP 오류(401·403·429·5xx 등), JSON이 아니거나 스키마 위반, 입력에 없는 `recommendedRouteId`, `headline` 40자 초과·빈 값, `keywords` 3개 초과·항목 12자 초과·빈 값, 제어·서식 문자(줄바꿈, 탭, 너비 없는 문자 등) 포함, `headline`·`keywords`에 숫자 포함(아라비아·전각·원문자 숫자. 서버 계산값과 어긋나지 않게).

서버 동작:

- Gemini REST `generateContent`를 한 번 부른다. `responseMimeType: application/json` + `responseSchema`(id는 요청 카드 id만 `enum`)로 구조화 JSON을 받고, 서버가 위 규칙으로 다시 검사한다.
- API 키는 `x-goog-api-key` 헤더로만 보낸다. URL 쿼리에 넣지 않는다.
- Gemini에 보내는 값: 도착 희망 시각, 여유시간, 카드별 옵션 이름(서버 값)·출발·도착 시각·소요시간·거리·통행료·도착 여유. **장소 이름, 좌표, 사용자 정보는 보내지 않는다.**
- **저장하지 않는다.** 요약과 입력 값을 DB·검색 기록(`search_history.ai_summary`는 계속 `NULL`)·캐시 어디에도 두지 않는다. 응답에 `Cache-Control: no-store`.
- 로그(`app.ai_summary`)에는 결과 종류(오류 클래스 이름)와 소요시간만 남긴다. 프롬프트, Gemini 응답, 입력 값, 키는 남기지 않는다.
- 서버 설정: `GEMINI_API_KEY`, `GEMINI_MODEL`, `AI_SUMMARY_TIMEOUT_SEC` (루트 `.env.example`). 키·모델이 없어도 서버는 시작한다.
- 실제 호출 테스트: `pytest -m gemini_live` (기본 실행에서 빠진다).

## 회원 (`users`, `social_accounts`)

### 사용자 객체

회원 API가 돌려주는 사용자 정보다.

```json
{ "id": "1", "name": "길잇", "email": "user@example.com", "provider": "email" }
```

- `id`: 문자열 (`users.id`)
- `name`: `users.nickname`. 소셜 가입자는 제공자 이름(Google `name`, 카카오 `kakao_account.profile.nickname`)을 20자로 자른 값이고, 없으면 "길잇 사용자"
- `email`: 소문자. **`null`일 수 있다** (이메일을 주지 않거나 검증되지 않은 이메일을 준 소셜 가입자, 주로 카카오)
- `provider`: **이번 세션의 로그인 방식** `email` | `google` | `kakao` (`sessions.login_provider`). 가입 방법이 아니다.

### 검증 규칙

프론트(`js/components/authModal.js`)도 같은 규칙으로 먼저 검사하지만, 서버가 다시 검사한다.

| 필드 | 규칙 | 오류 `message` |
| --- | --- | --- |
| `name` | 앞뒤 공백 제거 후 2~20자 | 이름은 2~20자로 입력해 주세요. |
| `email` | 앞뒤 공백 제거·소문자 변환 후 이메일 형식, 254자 이하 | 올바른 이메일 형식이 아닙니다. |
| `password` | 8~64자, 영문과 숫자를 모두 포함, UTF-8 72바이트 이하 (bcrypt 한계) | 비밀번호는 영문과 숫자를 포함해 8~64자로 입력해 주세요. |
| `agreeTerms`, `agreePrivacy` | 둘 다 `true` | 필수 약관에 모두 동의해 주세요. |

### 소셜 계정 처리 (같은 이메일)

이메일이 있는 계정은 이메일 하나당 하나다 (`users.email` UNIQUE, NULL은 여러 개 허용). **계정을 이메일로 자동 연결하지 않는다.**

| 상황 | 처리 |
| --- | --- |
| 이메일 회원가입, 같은 이메일 계정이 이미 있음 (가입 방법 무관) | `409` "이미 가입된 이메일입니다." |
| 소셜 로그인, `social_accounts`에 `(provider, provider_user_id)`가 있음 | 그 계정으로 로그인. 제공자 쪽 이메일·이름이 바뀌어도 DB는 바꾸지 않는다 |
| 소셜 첫 로그인, **검증된** 이메일이 기존 계정과 같음 (이메일 가입이든 다른 소셜이든) | 계정을 만들지도 연결하지도 않는다 → `auth_result=email_exists` |
| 소셜 첫 로그인, 이메일이 없거나 검증되지 않음 | `email` NULL로 새 계정 (미검증 이메일은 저장하지 않는다. 기존 계정과 같아도 별도 계정) |
| 소셜 첫 로그인, 검증된 새 이메일 | 그 이메일로 새 계정 |

- `provider_user_id`: Google `sub`, 카카오 회원번호 `id`(문자열로 저장). 같은 값이라도 제공자가 다르면 다른 계정이다.
- 검증된 이메일: Google은 `email_verified`가 참, 카카오는 `is_email_valid`와 `is_email_verified`가 모두 참일 때.
- 자동 연결하지 않는 이유: 이메일 회원가입은 이메일 소유를 확인하지 않는다. 남이 피해자 이메일로 먼저 가입해 두면, 피해자의 소셜 로그인이 그 계정에 붙어 공격자도 같은 계정에 들어갈 수 있다. 계정 연결은 나중에 로그인한 상태의 "내 정보"에서만 제공한다.
- 소셜 가입은 `users`(`password_hash` NULL)와 `social_accounts`를 한 트랜잭션으로 넣는다. `agreed_at`은 가입 시각이다 (로그인 모달의 "계속하면 서비스 이용약관 및 개인정보 처리방침에 동의하게 됩니다." 안내를 동의로 본다).
- 같은 소셜 계정으로 동시에 첫 로그인해도 계정은 하나만 생기고 모두 그 계정으로 로그인된다 (UNIQUE 위반이면 다시 조회한다).
- 소셜 전용 계정은 이메일 로그인을 할 수 없다 (`401`, 계정 없음과 같은 응답).

### POST /api/auth/signup

로그인: 불필요

요청:

```json
{ "name": "길잇", "email": "user@example.com", "password": "gilit1234", "agreeTerms": true, "agreePrivacy": true }
```

응답: `201` + 사용자 객체 (`provider`는 `email`). 가입만 하고 로그인 세션은 만들지 않는다. 프론트는 로그인 화면으로 돌아가 이메일을 채워 둔다.

```json
{ "id": "1", "name": "길잇", "email": "user@example.com", "provider": "email" }
```

DB: `users`에 `email`(소문자), `password_hash`(bcrypt), `nickname`(= `name`), `agreed_at`(= 지금)을 넣는다. 중복 검사는 먼저 조회하지 말고 INSERT에서 UNIQUE 위반(MySQL 오류 1062)을 받아 `409`로 바꾼다. 동시에 가입해도 하나만 성공한다.

오류: `400` 검증 실패 (위 표의 `message`), `403` 출처 검사, `409` "이미 가입된 이메일입니다.", `429` 횟수 제한 (IP별 시간당 10회. 검증에 실패한 요청은 세지 않는다)

### POST /api/auth/login

로그인: 불필요

요청:

```json
{ "email": "user@example.com", "password": "gilit1234" }
```

응답: `200` + `gilit_session` 쿠키 + 사용자 객체 (`provider`는 `email`). `users.last_login_at`을 지금 시각으로 갱신한다. 이메일은 앞뒤 공백 제거·소문자로 비교한다.

오류: `400` 이메일 형식 오류·비밀번호 없음 ("비밀번호를 입력해 주세요."), `403` 출처 검사, `429` 횟수 제한 (IP별·이메일별 분당 5회, 성공한 로그인도 센다).
`401` "이메일 또는 비밀번호가 올바르지 않습니다."는 계정이 없을 때, 소셜 전용 계정(`password_hash` NULL)일 때, 비밀번호가 틀렸을 때 모두 같은 응답이다. 계정이 없거나 소셜 전용일 때도 같은 cost의 더미 해시로 bcrypt 비교를 한 번 수행해 응답 시간으로 계정 존재가 드러나지 않게 한다.

### POST /api/auth/logout

로그인: 불필요 (세션이 없어도 `204`). 본문과 `Content-Type` 없이 보내도 된다.

세션을 지우고 쿠키를 만료시킨다 (`Max-Age=0`). 응답: `204` (본문 없음). 다른 출처에서 보내면 `403`이고 세션은 그대로다.

### GET /api/auth/me

로그인: **필요**

새로고침 등으로 서버 세션 기준의 로그인 상태를 확인할 때 쓴다. 응답: `200` + 사용자 객체

오류: `401` "로그인이 필요합니다." (세션 없음, 만료, 모르는 토큰 모두)

### PATCH /api/auth/me (닉네임 변경)

로그인: **필요**. 구현: `backend/app/api/auth.py`, 규칙: `backend/app/auth/nickname.py` (프론트 `frontend/js/mypage.js`와 같은 규칙)

요청:

```json
{ "name": "길잇_01" }
```

응답: `200` + 갱신된 사용자 객체 (`provider`는 이번 세션의 로그인 방식 그대로)

```json
{ "id": "1", "name": "길잇_01", "email": "user@example.com", "provider": "google" }
```

규칙 (서버와 프론트가 같은 문장을 주석으로 둔다)

- NFC 정규화 후 앞뒤 공백 제거, 길이 2~20자(글자 수 기준)
- 허용 문자: 한글 완성형(가-힣), 영문(A-Za-z), 숫자(0-9), 공백(스페이스), 특수문자 - _ ! # 만
- 한글·영문·숫자 중 최소 1자 포함, 연속 공백 불허
- 불허: 그 외 문자, 이모지, 한글 자모 단독, 탭·줄바꿈 등 스페이스 이외의 공백 문자
- 중복 닉네임 허용
- 규칙은 변경 요청 값에만 적용한다(기존 닉네임은 검사하지 않는다)

동작

- 저장하는 값은 정규화·앞뒤 공백 제거 뒤의 값이다. 앞뒤에서 지우는 문자는 JavaScript `String.prototype.trim()`과 같은 집합이다.
- 현재 닉네임과 같은 값이면 저장하지 않고 `200` (현재 사용자 그대로).
- 같은 사용자의 다른 세션에도 바로 반영된다 (`GET /api/auth/me`가 DB 값을 읽는다).
- 소셜 로그인은 처음 가입할 때만 제공자 이름을 닉네임으로 쓴다. 다시 로그인해도 바꾼 닉네임을 덮어쓰지 않는다.

오류: 규칙 위반은 `400` + `{ "message", "code" }`. 검사 순서는 아래 표의 위에서 아래다.

| `code` | 언제 | `message` |
| --- | --- | --- |
| `empty` | 빈 값, 공백만, `name` 없음, 문자열이 아님 | 닉네임을 입력해 주세요. |
| `chars` | 허용 문자 밖 (이모지, 자모 단독, `.` `@` 등, 탭·줄바꿈·전각 공백) | 사용할 수 없는 문자가 있어요. 한글, 영문, 숫자, 공백, - _ ! #만 쓸 수 있어요. |
| `spaces` | 공백 두 칸 이상 연속 | 공백은 한 칸씩만 쓸 수 있어요. |
| `length` | 2자 미만 또는 20자 초과 | 닉네임은 2~20자로 입력해 주세요. |
| `required` | 한글·영문·숫자가 하나도 없음 (`--`, `!#` 등) | 한글, 영문, 숫자를 1자 이상 포함해 주세요. |

그 밖의 오류: `400` "요청 본문은 JSON 객체여야 합니다.", `401` "로그인이 필요합니다.", `403` 허용되지 않은 출처.

서버·프론트 결과가 같은지는 공용 사례 파일 `frontend/tests/fixtures/nickname-cases.json`을 `backend/tests/test_nickname.py`와 `frontend/tests/mypage.test.mjs`가 함께 읽어 확인한다.

### 소셜 로그인 (Google, 카카오)

제공자는 `google`, `kakao` 두 가지다. 서버에 설정되지 않은 제공자는 `start`가 곧바로 `auth_result=failed`로 돌려보낸다. 그 밖의 이름(`naver` 등)은 `404`.

**`GET /api/auth/{provider}/start`** — 프론트는 `fetch`가 아니라 페이지 이동(`location.assign`)으로 연다.

1. 서버가 state(무작위)와 PKCE verifier를 만들어 `gilit_oauth` 쿠키(HMAC-SHA256 서명, 10분)에 담는다.
2. 제공자 인증 화면으로 `302`. Google은 PKCE(S256)와 `prompt=select_account`를 붙인다. 카카오는 공식 문서에 PKCE 파라미터가 없어 state만 쓴다 (client secret으로 토큰 교환).

**`GET /api/auth/{provider}/callback`** — 제공자가 사용자를 돌려보내는 주소. 콘솔에 `{OAUTH_REDIRECT_BASE}/api/auth/{provider}/callback`(개발: `http://localhost:8000/api/auth/google/callback`, `.../kakao/callback`)으로 등록한다.

1. `error=access_denied`(사용자가 취소)면 `cancelled`. 다른 `error`는 `failed`.
2. `gilit_oauth` 쿠키의 서명·만료·제공자를 확인하고, 쿠키의 state와 쿼리의 `state`를 비교한다. 쿠키가 없거나(다른 브라우저에서 연 링크) 한 번 쓴 state면 `failed`.
3. 인가 코드를 토큰으로 바꾸고 프로필(`sub`/`id`, 이메일, 검증 여부, 이름)을 가져온다. 실패하면 `failed`.
4. 위 "소셜 계정 처리"대로 로그인하거나 가입한다. 세션을 만들고 `gilit_session`을 내려준다 (이전 세션은 지운다).
5. `/pages/search.html?auth_result={결과}`로 `302`. `gilit_oauth`는 결과와 상관없이 지운다.

| `auth_result` | 뜻 | 세션 | 프론트 안내 (예) |
| --- | --- | --- | --- |
| `success` | 로그인(또는 첫 가입) 성공 | 만듦 | 없음. `/api/auth/me` 확인 후 메인 화면(`/index.html`)으로 이동. 결과 화면에서 시작한 로그인은 그 결과 화면(쿼리 포함)으로, 보호된 화면에 들어가려다 로그인한 경우는 그 화면으로 |
| `cancelled` | 사용자가 제공자 화면에서 취소 | 없음 | 소셜 로그인이 취소되었습니다. |
| `email_exists` | 검증된 이메일이 다른 방법으로 가입한 계정과 같음 | 없음 | 이미 가입된 이메일입니다. 기존에 쓰던 방법으로 로그인해 주세요. |
| `failed` | 그 밖의 모든 실패 (state 검사, 토큰 교환, 설정 없음, 서버 오류) | 없음 | 소셜 로그인에 실패했습니다. 다시 시도해 주세요. |

실패 사유는 서버 로그에만 남긴다 (인가 코드·state·토큰 값은 남기지 않는다). 콜백은 `Cache-Control: no-store`다.

## 즐겨찾기 (`favorite_places`, 로그인 필요, **구현됨**)

모든 즐겨찾기 API는 로그인이 필요하고(`require_user`) 세션 사용자의 것만 다룬다. 쿼리는 언제나 `WHERE id = ? AND user_id = ?`다.

- `401` "로그인이 필요합니다.": 세션 없음·만료. 프론트는 비로그인이면 **호출하지 않는다** (홈 화면 포함).
- `404` "찾을 수 없습니다.": `id`가 없거나, 숫자가 아니거나(`abc`, `-1`, `1.0`), 남의 것이거나, 이미 지운 것. 남의 데이터가 있는지 드러내지 않으려고 모두 같은 응답이다.
- `409`: "이미 같은 이름의 즐겨찾기가 있습니다." 또는 "즐겨찾기는 최대 20개까지 저장할 수 있습니다."

필드 매핑: `name` = `place_name`(사용자가 붙인 별칭), `type` = `label`, `address` = `address`, `lat`·`lng` = 같은 이름. `id`는 문자열.

| 필드 | 규칙 (서버가 직접 검사, 실패하면 `400`) | 오류 `message` |
| --- | --- | --- |
| `name` | 앞뒤 공백 제거·연속 공백 하나로, 제어·서식 문자 불가, 1~100자 | 장소 이름은 1~100자로 입력해 주세요. |
| `type` | `집` `학교` `회사` `기타` 중 하나. POST에서 생략하면 `기타` | 분류는 집, 학교, 회사, 기타 중 하나여야 합니다. |
| `address` | 255자 이하, 빈 값이면 `null` | 주소는 255자 이하로 입력해 주세요. |
| `lat`, `lng` | 둘 다 보내거나 둘 다 생략. 숫자(문자열 불가), -90~90 / -180~180. 소수 7자리로 맞춘다 | 위도와 경도는 함께, 올바른 범위의 숫자로 보내 주세요. |

- 같은 이름: 같은 사용자 안에서 별칭은 하나다. **대소문자·악센트·전각을 구분하지 않는다** (`Home`=`home`, `Café`=`cafe`, `Ａ`=`A`). 다른 사용자, 같은 좌표의 다른 이름은 허용.
- 개수: 사용자당 최대 20개. 동시에 추가해도 넘지 않는다.

### GET /api/favorites

추가한 순서(오래된 것이 먼저)로 돌려준다. `200`

```json
[
  { "id": "1", "name": "집", "address": "경상남도 김해시 내외중앙로 47", "type": "집", "lat": 35.2285, "lng": 128.8894 }
]
```

### POST /api/favorites

```json
{ "name": "집", "address": "경상남도 김해시 내외중앙로 47", "type": "집", "lat": 35.2285, "lng": 128.8894 }
```

- `lat`·`lng`가 있으면 그대로 쓴다 (**권장**: 장소 검색에서 고른 좌표를 함께 보낸다).
  - 프론트: 즐겨찾기 화면의 장소 추가 모달은 자동완성 목록에서 장소를 골라야 저장할 수 있고, 고른 장소의 `address`·`lat`·`lng`를 보낸다. 결과 화면의 목적지 별은 쿼리 좌표가 없을 때만 `GET /api/places`로 이름을 찾아, 이름이 정확히 같은 결과가 하나일 때 그 좌표·주소를 보낸다. 주소는 결과 화면 쿼리의 `toAddress`(길찾기 화면에서 자동완성으로 고른 목적지의 주소, 255자 이하, 서버로는 보내지 않음)가 있으면 그것을 쓰고, 없으면 이름 검색 결과의 주소, 그것도 없으면 장소 이름이다.
- 없으면 서버가 `address`(없으면 `name`)로 장소를 검색해 **결과가 정확히 하나일 때만** 그 좌표를 쓴다 (이름이 정확히 같은 결과가 있으면 그것). 없거나 여러 개이거나 서버가 mock 길찾기 모드면 `400` "장소 위치를 찾을 수 없습니다. 장소를 검색해서 선택해 주세요." 길찾기 API 장애는 `502`·`503`·`504`.

응답: `201` + 즐겨찾기 하나 (위와 같은 형식). 오류: `400`, `401`, `403`(출처), `409`

### PATCH /api/favorites?id=

보낸 필드만 바꾼다. 이름·분류는 따로 바꿀 수 있고, **장소를 바꿀 때는 `address`·`lat`·`lng`를 함께** 보낸다 (`address`는 `null` 가능). 좌표 없이 주소만 바꾸는 것은 안 된다 (서버가 다시 찾지 않는다).

```json
{ "name": "우리 집", "type": "집" }
{ "address": "부산광역시 동구 중앙대로 206", "lat": 35.1151, "lng": 129.0414 }
```

응답: `200` + 수정된 즐겨찾기. 오류: `400`("장소를 바꿀 때는 address, lat, lng를 함께 보내 주세요.", "바꿀 내용이 없습니다." 등), `401`, `404`, `409`(다른 즐겨찾기와 같은 이름. 자기 이름의 대소문자만 바꾸는 것은 된다)

### DELETE /api/favorites?id=

응답: `204` (본문 없음). 오류: `401`, `404`

## 검색 기록 (`search_history`, 조회·삭제는 로그인 필요, **구현됨**)

`search_history`는 **로그인 사용자의 검색 기록**이다. 모든 행은 그 사용자의 `user_id`를 가진다 (`NOT NULL`, 마이그레이션 004). 저장·조회·삭제 모두 현재 세션의 `user_id`와 일치하는 행만 다룬다.

- **저장은 서버가 자동으로 한다.** `GET /api/routes`가 성공(`200`)했을 때만 저장한다. 프론트는 저장 요청을 보내지 않는다 (`POST /api/history`는 없다).
- **조회할 때 같은 검색을 묶는다.** 기준은 (출발지 이름, 목적지 이름, 도착 희망 시각의 시:분, KST)이고, 묶음마다 가장 최근 것 하나가 카드가 된다. 이름은 대소문자를 구분하고, 여유시간은 묶음을 나누지 않는다.
- **삭제는 행 삭제다.** 카드를 지우면 그 묶음의 행을 지운다. 탈퇴하면 그 사용자의 행을 모두 지운다 (`ON DELETE CASCADE`).
- 사용자당 최근 200개 행까지 유지하고, 넘으면 오래된 것부터 지운다.

### 자동 저장 (`GET /api/routes`)

| 상황 | 저장 |
| --- | --- |
| `200` 응답 (일부 옵션만 성공한 경우 포함, 응답 캐시 적중 포함) | 저장 |
| `400`, `422`, `5xx` 등 실패 응답 | 저장 안 함 |
| 로그인 사용자 | `user_id` = 세션 사용자 |
| 비로그인 (세션 없음·만료) | **저장 안 함.** 경로 응답만 돌려준다 |
| 로그인 사용자가 같은 검색(위 묶기 기준)을 **5분 안에** 다시 함 | 저장 안 함 (새로고침·뒤로 가기). 5분이 지나면 새 행 |

- 저장 값: 출발지·목적지 이름(공백 정리, 100자까지), 실제로 경로 계산에 쓴 좌표(소수 7자리. 이름으로 확정한 경우 그 좌표), 도착 희망 시각, 여유시간, 추천 카드의 권장 출발 시각(추천 카드가 없으면 `NULL`), 이동수단 `car`. `ai_summary`는 `NULL`.
- 저장은 응답을 보낸 뒤 백그라운드에서 한다. 세션 확인·저장이 실패해도 경로 응답에는 영향이 없다 (서버 로그에만 남는다).
- **개인정보:** 비로그인 검색은 저장하지 않는다. 로그인 사용자의 검색만 위의 검색 조건(출발지·목적지 이름과 좌표, 도착 희망 시각, 여유시간, 권장 출발 시각, 이동수단)과 저장 시각으로 저장하고, IP·쿠키·기기 정보는 저장하지 않는다. 사용자가 기록을 지우거나 탈퇴하면 행이 지워진다. 개인정보 처리방침에 이 내용을 적는다.

### GET /api/history?limit=

로그인: **필요**. 최신순, 묶은 뒤 `limit`개 (기본 20, 1~50 정수). 그 밖의 값(`0`, `51`, `abc`, `1.5`, 빈 값)은 `400` "개수는 1~50 사이의 정수여야 합니다."

```json
[
  {
    "id": "12",
    "from": "김해시청",
    "to": "동의대학교",
    "arriveTime": "2026-11-02T09:00:00+09:00",
    "buffer": 10,
    "departTime": "2026-11-02T08:12:00+09:00",
    "fromLat": 35.2285, "fromLng": 128.8894, "toLat": 35.1441, "toLng": 129.0336
  }
]
```

- `id`: 묶음의 대표(가장 최근) 행. 삭제에 쓴다.
- `departTime`, 좌표: 없으면 `null`. 다시 검색할 때 `buffer`와 좌표를 함께 넘기면 장소 확정을 건너뛴다.
- 프론트: 기록 카드의 "다시 검색"(즐겨찾기·기록 화면, 길찾기 화면의 최근 검색)은 위도·경도가 둘 다 있는 쪽의 좌표를 결과 화면 쿼리(`fromLat`… )로 넘긴다. 결과 화면의 목적지 별은 그 좌표로 즐겨찾기를 저장한다.
- 매핑: `from` = `origin_name`, `to` = `dest_name`, `arriveTime` = `arrive_at`, `buffer` = `buffer_min`, `departTime` = `recommended_depart_at`, `fromLat`… = `origin_lat`…

오류: `400`, `401`

### DELETE /api/history?id=

**카드 한 장**(그 `id`와 같은 검색 묶음 전체)을 내 목록에서 지운다. 묶음 안의 어느 행 `id`로 지워도 같다. 응답: `204`

오류: `401`, `404`(없음, 남의 것, 이미 지운 것, 숫자가 아닌 `id`. `id=`가 비어 있어도 전체 삭제로 넘어가지 않고 `404`)

### DELETE /api/history

`id` 없이 보내면 내 기록 **전체**를 지운다. 지울 것이 없어도 `204`. 오류: `401`

## 이용 통계

### GET /api/stats (사이트 전체 이용 통계)

로그인 **필요**. 세션이 없으면 `401`. 데이터 소스에 문제가 있으면 `200`에서 해당 소스의 상태와 빈 필드를 반환한다. 응답은 `Cache-Control: no-store`를 사용한다.

- `days`: `1`, `7`, `31`만 지원. 생략하면 `7`. 그 밖의 값이나 중복 파라미터는 `400` `{ "message": "기간(days)은 1, 7, 31만 지원합니다." }`
- 선택 기간은 KST 기준 오늘을 포함한다. `days=1`은 오늘 00:00, `days=7`은 6일 전 00:00, `days=31`은 30일 전 00:00부터 요청 시각까지다.

| 필드 | 의미 |
| --- | --- |
| `days`, `timeZone`, `from`, `to` | 선택 일수, `Asia/Seoul`, 선택 기간 첫날, 오늘 (`YYYY-MM-DD`) |
| `visitorStatus` | `ok` (표시 가능한 값 있음), `empty` (데이터 없음), `unavailable` (미설정·권한·조회 오류 등) |
| `visitorPeriods` | 조회한 지표별 날짜 범위. 각 값의 `startDate`와 `endDate`는 모두 포함 |
| `todayVisitors`, `monthVisitors`, `totalVisitors`, `periodVisitors` | GA4 고유 방문자 수 `totalUsers`. 데이터가 없으면 `null` |
| `dailyVisitors` | `{ date, count }`가 선택 일수만큼. 가장 오래된 날부터 오늘까지. 확인된 무방문일은 0, 미수집일 또는 조회 불가일은 `null` |
| `dayChangePct`, `periodChangePct` | 오늘과 어제, 선택 기간과 바로 앞 같은 길이 기간의 사용자 수 변화율(%). 기준값이 0이거나 어느 쪽이든 조회되지 않으면 `null` |
| `weekVisitors`, `weekChangePct` | 7일 요청에서만 제공되는 기존 주간 값. 다른 기간에서는 `null` |
| `searchStatus` | `ok` (조회 완료), `unavailable` (저장소 없음·조회 오류) |
| `totalSearches` | 선택 기간 내 보관 중인 로그인 사용자 검색 행 수. 조회 불가 시 `null` |
| `popularOrigins`, `popularDestinations` | 각각 `{ name, count }` 최대 5개. 해당 순위가 비었거나 조회 불가하면 `[]` |

방문자의 각 기간은 GA4 속성의 한국 시간 기준이다. 오늘·어제는 각 해당 날짜의 일별 지표, 추이는 선택 기간 첫날부터 오늘, 이번 달은 월초부터 오늘, 누적은 설정된 첫 수집일(`GA4_COLLECTION_START_DATE`)부터 오늘이다. 월초 또는 선택 기간 시작일이 첫 수집일보다 빠르면 수집 시작일 이후만 조회한다. 오늘 값은 GA4 처리 지연으로 바뀔 수 있다. 전체 보고서에 행이 없거나 GA4가 일별 데이터를 제한한 경우에는 일별 빈 구간을 미확인(`null`)으로 남긴다. 수집이 시작된 기간에 일부 날짜 행이 있는 정상 일별 보고서에서는 그 기간 내 누락 날짜만 0으로 채운다.

선택 기간 고유 방문자와 직전 같은 길이 기간 고유 방문자는 **날짜 차원 없는 별도 보고서**로 조회한다. 수집 시작일보다 앞선 날짜는 추이에서 `null`이며, 선택 기간 합계는 GA4에서 실제로 조회한 범위에 해당한다. 비교는 두 기간의 전체 날짜가 수집 시작일 이후에 있어야 가능하다. GA4 응답 메타데이터의 시간대가 `Asia/Seoul`이어야 조회값을 사용한다.

검색 수와 장소 순위는 `search_history.created_at`의 KST 선택 기간 첫날 00:00:00부터 요청 시각까지 저장된 행을 센다. 31일 선택에도 사용자별 보관 한도와 삭제 정책이 적용된다. 이름 앞뒤 일반 공백을 제거하고 빈 이름과 NULL을 해당 순위에서 제외한다. 횟수 내림차순, 동률은 대소문자를 구분하는 UTF-8 장소명 오름차순이다. 카드 묶기와 별개이며 5분 이내 재검색 저장 중복 방지, 사용자당 최신 200행 한도 및 기록·회원 삭제가 결과에 반영된다. 비로그인 검색은 저장 범위 밖이다. 응답에 사용자 ID·좌표·개별 기록은 없다. 보관된 로그인 검색과 전체 GA4 방문자의 집계 대상이 달라 화면의 방문자당 평균은 **데이터 없음**으로 표시한다.

### GET /api/stats/me?range=week (내 이용 통계, 구현됨)

로그인: **필요** (없으면 `401`). 마이페이지 "이용 통계"가 쓴다 (`getMyStats`). `USE_MOCK`(전체 mock 스위치)이 `true`일 때만 `api.js` 안의 mock을 쓰고, 그 밖에는 항상 이 API를 부른다. `USE_MOCK_STATS`는 통계 화면(`getStats`, `GET /api/stats`)에만 적용되고 이 API와는 무관하다.

사이트 전체 통계(`GET /api/stats`, 통계 화면)와는 응답이 다른 **별도 경로**다. 로그인한 사용자 한 명의 검색 기록(`search_history`)만 센다. 새 표나 따로 보관하는 값은 없다.

- `range`: `week`만 지원한다. 없으면 `week`. 그 밖의 값(빈 값, `WEEK`, `month` 등)은 `400` `{ "message": "기간(range)은 week만 지원합니다." }`

```json
{
  "range": "week",
  "from": "2026-11-13",
  "to": "2026-11-19",
  "daily": [
    { "date": "2026-11-13", "count": 1 },
    { "date": "2026-11-14", "count": 0 },
    { "date": "2026-11-15", "count": 0 },
    { "date": "2026-11-16", "count": 3 },
    { "date": "2026-11-17", "count": 0 },
    { "date": "2026-11-18", "count": 0 },
    { "date": "2026-11-19", "count": 2 }
  ],
  "total": 6,
  "topPlace": "동의대학교"
}
```

집계 규칙
- 기간: 오늘을 포함한 최근 7일. 한국 시간(KST) 날짜 기준으로 `오늘 -6일 0시 ~ 지금`. `from`은 첫날, `to`는 오늘이다
- 기준 시각: `created_at`(검색한 시각, DB에 KST로 저장). 도착 희망 시각(`arrive_at`)이 아니다. 지금보다 뒤의 `created_at`은 세지 않는다
- `daily`: 항상 7개, 오래된 날 → 오늘. 검색이 없는 날은 `count: 0`
- `total`: 7일 합계 (`daily`의 `count` 합과 같다)
- 횟수: 행 하나가 1회다. 검색 기록 화면의 "같은 검색" 묶기와 상관없다. 같은 검색을 5분 안에 다시 하면 기록 자체가 저장되지 않으므로 세지 않는다 ("자동 저장")
- `topPlace`: 7일 안의 목적지 이름(`dest_name`) 기준 최다. 이름은 그대로 비교한다(대소문자·공백 구분). 동률이면 그중 가장 최근에 검색한 곳. 목적지 이름이 없는 행은 횟수에는 넣고 여기서는 뺀다. 셀 것이 없으면 `null`
- 기록을 지우면(`DELETE /api/history`) 통계도 함께 줄어든다
- 사용자당 기록은 최근 200행까지만 남으므로(`MAX_ATTACHED_ROWS`), 7일 동안 200회를 넘게 검색하면 오래된 검색은 세지 않는다
- 날짜 묶기는 DB 시간대 함수가 아니라 서버 코드(`app/history/stats.py`)에서 한다

오류: `400`(range), `401`, `503`(검색 기록 저장소를 쓸 수 없음)

## 방문 로그

### POST /api/visit

로그인: 불필요

페이지를 열 때 한 번 호출한다.

```json
{ "path": "/pages/search.html" }
```

- `path`: `/`로 시작, 255자 이하. 쿼리 문자열(`?` 뒤)은 서버가 잘라서 저장한다 (공유 링크의 장소 이름이 로그에 남지 않게).
- `session_id`: 요청 본문으로 받지 않는다. 서버가 방문자 쿠키(`gilit_vid`, `HttpOnly`, 무작위 32바이트 hex = 64자, 1년)를 확인하고, 없으면 새로 발급해 그 값을 저장한다.
- `user_id`: 로그인 상태면 세션 사용자, 아니면 NULL

응답: `204` (본문 없음). 오류: `400`

## DB 매핑

| API | 필드 | DB 컬럼 |
| --- | --- | --- |
| 회원 | `name` | `users.nickname` |
| 회원 | `provider` | `sessions.login_provider` (이번 세션의 로그인 방식) |
| 회원가입 | `agreeTerms`·`agreePrivacy` | `users.agreed_at` (동의 시각. 소셜 가입은 가입 시각) |
| 소셜 로그인 | 제공자 사용자 ID (Google `sub`, 카카오 `id`) | `social_accounts.provider_user_id` |
| 즐겨찾기 | `name`, `type`, `address`, `lat`, `lng` | `favorite_places.place_name`, `label`, `address`, `lat`, `lng` |
| 검색 기록 | `from`, `to`, `arriveTime` | `search_history.origin_name`, `dest_name`, `arrive_at` |
| 검색 기록 | `buffer`, `departTime`, `fromLat`·`fromLng`·`toLat`·`toLng` | `buffer_min`, `recommended_depart_at`, `origin_lat`·`origin_lng`·`dest_lat`·`dest_lng` |
| 검색 기록 | (응답에 없음) | `travel_mode`(지금은 `car`), `ai_summary`(지금은 `NULL`), `created_at`(저장 시각) |
| 공통 | `id` (문자열) | 각 테이블 `id` (BIGINT) |

## 해민과 정할 것

### [해민과 합의 필요] 출발시각 API (`POST /api/departure`)

1. **필드 표기**: 이 API만 snake_case(`recommended_depart_at`)이고 나머지 명세와 프론트는 camelCase(`departTime`)다. 둘 중 하나로 통일한다. camelCase로 맞추면 서버에서 별칭(alias)만 바꾸면 된다.
2. **`/api/routes`와의 관계**: (나)로 구현했다. `GET /api/routes`가 경로 옵션마다 이 엔진으로 `departTime`을 계산한다. `POST /api/departure`는 단일 계산용으로 남긴다.
3. **좌표 전달**: 이 API는 좌표가 필수다. 지금 검색 조건 URL 쿼리(`from`, `to`)에는 장소 이름만 있어서, 결과 화면이 좌표를 알려면 쿼리에 좌표를 더하거나 장소 id로 다시 조회해야 한다.
4. **개발 환경 주소**: 프론트 `config.js`의 `BASE_URL`은 `/api`(같은 출처)다. Live Server(5500)와 uvicorn(8000)을 따로 띄우면 `http://127.0.0.1:8000/api`로 바꿔야 한다. 배포 때는 같은 출처로 두면 CORS가 필요 없다.
5. **오류 코드**: 입력 오류 400, 계산 불가 422, 외부 API 오류 502/503/504. 프론트는 4xx의 `message`를 그대로 보여 주고 5xx는 일반 문장으로 바꾼다 (지금 `api.js` 동작과 같다).

### [해민과 합의 필요] 경로 비교 (`GET /api/routes`)

1. **`js/mock/routes.json` 갱신**: `id`가 `route-1` 형식에서 `recommend` 등 옵션 키로 바뀌고 `options`, `bufferApplied`, `converged`가 생겼다. 목업을 바꾸면 `js/mock/routeGraph.json`의 `routeId`도 같이 바꿔야 그래프가 계속 짝지어진다.
2. **합쳐진 카드 표시**: `options`가 2개 이상이면(예: 추천 = 최단시간) 태그를 "추천 · 최단시간"처럼 보여 줄지.
3. **`bufferApplied=false` 안내**: 지금 카드는 요청한 여유시간을 항상 "여유 10분"으로 표시한다. 반영하지 못했을 때 "여유시간 미반영"을 보여 줄지.
4. **카드 4개**: 태그 색(`tag-3`)과 지도 색(`ROUTE_COLORS`)이 3개까지만 있다. 4번째 카드의 색을 정한다.
5. **색 기준**: 지금 색은 카드 순서(index)에 붙는다. 옵션(`id`)마다 색을 고정할지.
6. **빠진 옵션 안내**: 빠진 옵션과 이유는 서버 로그에만 있다. 화면에 "무료도로 경로 없음" 같은 안내가 필요하면 응답 형식을 다시 정한다.

### 그 밖의 항목

- 장소 검색 호출 방식: 프론트엔드가 장소 검색 API를 직접 호출할지, 백엔드 `GET /api/places`가 중계할지 (해민과 합의 필요)
- `from`, `to` 형식: 지금은 장소 이름만 전달한다. 출발시각 계산에는 좌표가 필요하다 (위 3번).
- ~~`aiSummary`를 `/api/routes`에 포함할지, 별도 API로 분리할지~~ → **별도 API `POST /api/routes/summary`로 정리** (아래 "해민에게 알릴 변경")

### [해민에게 알릴 변경] AI 경로 요약 (`POST /api/routes/summary`)

1. **별도 API로 분리**: AI 요약은 `/api/routes` 응답에 넣지 않는다. Gemini 응답 대기(최대 6초)가 경로 카드 표시를 늦추지 않게 하려는 것이다. 카드의 `aiSummary`(고정 안내 문구)는 화면 호환용으로 당분간 남긴다. 새 카드에서 쓰지 않게 되면 뺄지 정한다.
2. **호출 시점**: `/api/routes` 성공 직후 그래프 요청과 병렬로 한 번. 요청 `routes`에는 카드의 `id, departTime, arriveTime, durationMin, distanceKm, toll`만 담는다 (`name`, `path`는 보내지 않는다).
3. **항상 200**: Gemini가 실패하면 `source: "rule"`이다. 오류 화면 대신 "AI 요약을 불러오지 못해 기본 비교를 표시합니다" 안내 + 같은 게이지·막대를 그린다. 400은 요청 값 문제뿐이다 (`code` 포함, 위 표).
4. **시각화 데이터**: 게이지는 `slackMin`과 `bufferMin`, 막대는 `comparison[].durationMin`(또는 `slackMin`), 결론 카드는 `recommendedRouteId`·`recommendedDepartTime`·`headline`, 칩은 `keywords`. 텍스트만 표시하지 않는다.
5. **표시 규칙**: `headline`·`keywords`는 AI가 만든 문자열이므로 `innerHTML`에 넣을 때 `escapeHtml`을 거친다. `slackMin`은 음수일 수 있다 (늦음).
6. **목업**: 프론트 연결 단계에서 `js/mock/routeSummary.json`을 이 응답 형식으로 만든다.
7. **프론트 제한 시간**: 10초 권장 (서버 Gemini 제한 6초보다 길게).

### 정해진 항목 (즐겨찾기·검색 기록)

- 즐겨찾기 좌표: 프론트가 장소 검색에서 고른 `lat`·`lng`를 함께 보낸다. 없으면 서버가 찾고, 못 찾으면 `400`.
- 응답 필드: 즐겨찾기에 `lat`·`lng`, 검색 기록에 `buffer`·`departTime`·좌표를 더했다. 프론트 mock JSON도 같은 필드로 맞춘다.
- 검색 기록 저장: 서버가 `GET /api/routes` 성공 때 자동으로 한다. `POST /api/history`는 만들지 않았다.
- 비로그인: 즐겨찾기·기록 API는 모두 `401`. 프론트는 비로그인이면 부르지 않는다. 로컬 저장은 하지 않는다.
- 검색 기록 저장은 로그인 사용자만이다. 비로그인 검색은 저장하지 않는다. 삭제는 카드 단위(같은 검색 묶음)로 행을 지운다.

### 정해진 항목 (회원)

- 소셜 로그인 경로: `GET /api/auth/{google|kakao}/start`, `/callback` (위 "소셜 로그인"). 프론트 `SOCIAL_AUTH_START_URLS`에 `start` 경로를 넣는다.
- 소셜 로그인 결과: `/pages/search.html?auth_result=success|cancelled|email_exists|failed`
- 같은 이메일의 소셜 계정은 자동 연결하지 않는다 (`email_exists`).
- 소셜 가입의 약관 동의: 로그인 모달 안내 문구를 동의로 보고 `agreed_at`에 가입 시각을 넣는다.
