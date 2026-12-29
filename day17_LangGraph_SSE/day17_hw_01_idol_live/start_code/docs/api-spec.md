# 버추얼 아이돌 챗봇 API 명세

같은 내용을 라우터별 카드로 보려면 `api-spec.html` 을 브라우저로 엽니다.

## 공통 규칙

- 서버 주소는 `http://127.0.0.1:8000` 이고, 요청 본문과 응답은 JSON 입니다. 사진만 그림 파일로 보냅니다
- 로그인이 필요한 요청은 `POST /login` 으로 받은 토큰을 헤더 `Authorization: Bearer 토큰` 에 넣어 보냅니다. 토큰은 1시간 뒤 만료됩니다
- 회원의 역할은 팬(`fan`)과 매니저(`manager`)입니다. 가입한 회원은 모두 팬입니다
- 시각은 한국 시각이고 `2027-01-10T20:00` 형식입니다. 오류 응답의 `detail` 에는 이유가 들어 있습니다

## 아이돌과 일정 `app/api/idols.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/idols` | 아이돌 목록 보기 | 누구나 | - | 목록. `idol_number`, `name`, `age`, `personality`, `world`, `likes`, `catchphrase`, `image_url` | 200 성공 |
| GET | `/idols/{idol_number}` | 아이돌 한 명의 프로필 보기 | 누구나 | 경로: `idol_number` | `idol_number`, `name`, `age`, `personality`, `world`, `likes`, `catchphrase`, `image_url` | 200 성공<br>404 없는 아이돌<br>422 번호가 숫자가 아님 |
| GET | `/schedules` | 일정 목록 보기 | 누구나 | 쿼리: `idol_number`(선택), `month`(선택. `2027-01` 형식) | 목록. `schedule_number`, `idol_number`, `title`, `kind`, `starts_at` | 200 성공<br>422 달의 형식이 틀림 |

## 회원 `app/api/auth.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/signup` | 팬으로 가입하기 | 누구나 | 본문: `login_id`(1~20자), `password`(1~50자), `nickname`(1~20자) | `nickname`, `role` | 200 성공<br>409 이미 있는 아이디<br>422 값이 비었거나 너무 긺 |
| POST | `/login` | 로그인하고 토큰 받기 | 누구나 | 본문: `login_id`, `password` | `token` | 200 성공<br>401 아이디 또는 비밀번호가 틀림<br>422 값이 비었음 |
| GET | `/me` | 내 닉네임과 역할 보기 | 로그인한 회원 | 헤더: 토큰 | `nickname`, `role` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨 |

## 대화 `app/api/chat.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/chat` | 아이돌에게 말하고 답을 한 번에 받기 | 로그인한 회원 | 헤더: 토큰, 본문: `idol_number`, `message`(1~500자) | `answer`, `image_url`(사진이 없으면 `null`) | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 아이돌<br>422 말이 비었거나 공백만 있음 |

## 팬 `app/api/fans.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/me/messages` | 고른 아이돌과 나눈 대화와 받은 사진 보기 | 로그인한 회원 | 헤더: 토큰, 쿼리: `idol_number` | 목록. `role`(`user` 는 팬, `assistant` 는 아이돌), `content`, `image_url`, `created_at` | 200 성공. 대화가 없으면 빈 목록<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 아이돌<br>422 번호가 숫자가 아님 |
| GET | `/me/memos` | 아이돌이 나에 대해 남긴 메모 보기 | 로그인한 회원 | 헤더: 토큰 | 목록. `memo_number`, `idol_number`, `content` | 200 성공. 메모가 없으면 빈 목록<br>401 토큰이 없거나 틀리거나 만료됨 |
| DELETE | `/me/memos/{memo_number}` | 내 메모 지우기 | 로그인한 회원 | 헤더: 토큰, 경로: `memo_number` | `memo_number` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 메모, 다른 팬의 메모<br>422 번호가 숫자가 아님 |

## 매니저 `app/api/manager.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/manager/schedules` | 일정 등록하기 | 매니저 | 헤더: 토큰, 본문: `idol_number`, `title`(1~50자), `kind`(라이브 방송, 팬미팅, 신곡 공개), `starts_at` | `schedule_number`, `idol_number`, `title`, `kind`, `starts_at` | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨<br>403 매니저가 아님<br>404 없는 아이돌<br>409 같은 시각에 이미 일정이 있음<br>422 값이 비었거나 시각의 형식이 틀림 |

## 사진 `app/main.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/profiles/{image_file}` | 아이돌의 프로필 사진 받기 | 누구나 | 경로: 사진 파일 이름 | PNG 사진 | 200 성공<br>404 없는 사진 |
| GET | `/photos/{image_file}` | 아이돌이 보낸 사진 받기. 응답의 `image_url` 에 적힌 주소 | 누구나 | 경로: 사진 파일 이름 | PNG 사진 | 200 성공<br>404 없는 사진 |
