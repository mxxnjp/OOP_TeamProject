# HUFS RUN: 졸업 좀 시켜주세요 (pygame OOP 프로젝트)

## 팀원용: 처음 받기 (clone)

[Git](https://git-scm.com/downloads)과 Python 3.13이 깔려 있어야 함. 원하는 폴더에서 터미널(또는 Git Bash)을 열고:

```bash
git clone https://github.com/mxxnjp/OOP_TeamProject.git
cd OOP_TeamProject
pip install -r requirements.txt
python main.py
```

- `OOP_TeamProject` 폴더가 생기고 그 안에 코드·그림이 전부 받아짐
- `pip install`은 처음 한 번만. 원래 `pygame`이 깔려 있으면 충돌하니 먼저 `pip uninstall pygame`
  (이 게임은 `pygame-ce`를 씀. 코드에서는 똑같이 `import pygame`)

## 팀원용: 최신 버전으로 업데이트 (pull)

다른 팀원이 올린 변경을 받을 때. 프로젝트 폴더(`OOP_TeamProject`) 안에서:

```bash
git pull
```

- `requirements.txt`가 바뀌었으면 `pip install -r requirements.txt`를 다시 한 번
- **내가 고친 파일이 있으면 pull이 막힐 수 있음** → 둘 중 하나:
  - 내 변경을 남길 때: 먼저 커밋하고 pull
    ```bash
    git add .
    git commit -m "무엇을 바꿨는지"
    git pull
    ```
  - 내 변경을 잠깐 치워 둘 때: `git stash` → `git pull` → `git stash pop`
- pull 후 "CONFLICT"가 뜨면 같은 줄을 둘이 고친 것. 해당 파일에서 `<<<<<<<` ~ `>>>>>>>` 부분을 골라 정리하고
  `git add 파일` → `git commit`. 헷갈리면 고치지 말고 팀에 물어보기

## 팀원용: 내 작업 올리기 (push)

```bash
git pull
git add .
git commit -m "무엇을 바꿨는지"
git push
```

- **push 전에 항상 pull 먼저** (남이 먼저 올린 게 있으면 push가 거절됨)
- 그림(`assets/`)을 바꿨으면 실행해서 화면 확인 후 올리기

## 실행

```bash
python main.py
```

실행 파일(.exe) 만들기 — 파이썬이 없는 컴퓨터에서 더블클릭으로 실행 (시연·제출용):

```bash
pip install -r requirements-dev.txt
python tools/build_exe.py
```

→ `dist/HUFS_RUN.exe` 하나에 그림(`assets/`)까지 다 들어감 (약 46MB, 처음 켤 때 3~4초 걸림).
`dist/`, `build/`는 `.gitignore`에 있어서 GitHub에 안 올라가니 .exe는 카톡·드라이브로 따로 전달.
오류 메시지를 보고 싶으면 `python tools/build_exe.py --console`.

## 게임 흐름
0. **캐릭터 선택**: 남학생 / 여학생 (앞모습 카드, ←→·마우스로 고르고 Enter·클릭). 플레이어도 움직이는 방향을 바라봄
   - 밤에 건물에 **처음 들어가면 그 건물 괴물 소개 카드**(`assets/ui/monster_cards/`, `settings.MONSTER_CARDS`), 건물마다 한 번, 아무 키로 닫음
   - 고른 뒤 **게임 설명 그림 2장**(게임 룰 → 조작 방법, `assets/ui/rules_*.png`, `settings.RULES_PAGES`). 아무 키·클릭으로 넘김, 프로그램 켜고 처음 한 번만
   - 그림: `assets/player/boy_down|up|left|right.png`, `girl_...` (없으면 색 동그라미로 대체)
   - 앞·왼쪽·뒤·오른쪽이 가로로 이어진 그림 한 장은 `python tools/cut_sprite_sheet.py 그림.png player boy` 로 4장 생성
     (지금 그림은 `--dark=12 --no-outline`으로 자름: 눈·머리 안 뚫리게 + 바깥 검은 테두리 제거)
1. **시작**: 중앙 **과방(교양관)** 에서 시작 → 전체 지도 화면 (안전지대, 체력 회복)
2. **낮 (1일차 60초 → 2일차 40초 → 3일차 20초 → 4일차부터 10초)**: 건물(1 도서관 / 2 학생회관 / 3 명수당 / 4 기숙사)을 클릭해서 입장 → 무기·물약 파밍 (지나가면 자동 습득)
   - 건물 입구(`H` 칸)로 가면 과방으로 복귀. 여러 건물을 돌아다닐 수 있음
   - 안 주운 아이템은 사라지지 않고 **다음 날까지 누적**됨 (미로는 고정)
3. **밤 (시간 제한 없음)**: 낮 시간이 끝나면 **그 자리에서 바로** 밤 → 아직 키를 못 얻은 건물에 괴물 등장
   - 밤에는 아이템이 **생기지도, 보이지도, 주워지지도 않음** (바닥에 남은 아이템은 다음 낮에 다시 주울 수 있음. 최종 스테이지 물약은 예외)
   - 아무 건물에서나 괴물 1마리를 쓰러뜨리면 그 건물의 **키** 획득 → "첫번째 키를 획득하였습니다" → 다시 낮
4. 반복해서 건물 4곳의 키를 모두 모으면 → "모든 구역 키를 획득하였습니다"
   - 마지막 괴물을 쓰러뜨린 건물에 **탈출구(EXIT)** 가 나타남 (낮으로 바뀌지 않음)
5. **최종 스테이지 (교수연구동)**: 최종 보스가 최종 탈출구 앞을 막고 있음 → 쓰러뜨리면 탈출구가 열림
   - 보스전에서 죽으면 키는 유지한 채 과방으로 → 다시 낮부터 무기 파밍 → 마지막 키를 얻은 건물의 EXIT(계속 열려 있음)로 가서 재도전
   - 교수연구동은 과방 지도에 없고, EXIT로만 갈 수 있음
6. **엔딩**: 졸업! → **대학원 vs 취업** 선택 → 시즌2 암시
   - 선택 화면은 움짤 `assets/ui/graduation.gif`를 화면 가운데에 재생 (`GraduationScene`), 그림 속 두 버튼 자리(`settings.GRADUATION_BUTTONS`)만 클릭됨.
     그림이 없으면 예전 글자 메뉴로 돌아감. 그림 속 안내 문장 줄(`settings.GRADUATION_SUBTITLE_RECT`)은 덮고 실제 걸린 날짜(`game.day`)로 다시 씀
7. 사망 시 목숨 -1, 목숨 3개 다 잃으면 GAME OVER → 처음부터

## 조작
| 키 | 동작 |
|---|---|
| WASD / 방향키 | 이동 |
| 좌클릭 | 공격 (마우스 방향) / 과방 지도에서는 건물 입장 |
| Space | 공격 (바라보는 방향, 마우스 없이 플레이) |
| 1, 2 | 창 / 활 선택 |
| 3 | 물약 (최대 체력 40% 회복, 쿨타임 3초, 최대 5개, 건물 괴물 잡으면 +1) |
| ESC | 일시정지 |
| F11 | 전체화면 / 창 모드 전환 |

## 개발자 모드 (테스트용 단축키, `devtools.py`)
`settings.DEV_MODE = True`일 때만 켜짐 (화면 오른쪽 위 노란 `DEV` 표시). **발표·배포용 .exe 만들 땐 `False`로.**

| 키 | 기능 |
|---|---|
| F1 | 단축키 도움말 켜기/끄기 |
| F2 | 무적 (데미지 안 받음) |
| F3 | 다음 키 1개 얻기 |
| F4 | 창·활(화살 30)·물약 3 지급 |
| F5 | STAGE 2(교수연구동)로 바로 (키 4개 자동 지급) |
| F6 | 지금 구역 괴물·보스 전부 처치 (정상 처치처럼 키·탈출구 처리) |
| F7 | 낮 ↔ 밤 |
| F8 | 지금 구역 탈출구로 순간이동 (일반 건물은 탈출구를 열어서 → 교수연구동) |
| F9 | 졸업(진로 선택) 화면으로 바로 |
| Ctrl+1~4 / Ctrl+0 | 건물 1~4 바로 입장 / 과방으로 |
| Ctrl+클릭 | 미로 안 클릭한 칸으로 순간이동 |

## 파일 구조 (클래스)
| 파일 | 클래스 | 역할 |
|---|---|---|
| `settings.py` | – | 밸런스 수치·건물/괴물 이름·색상 상수 (여기만 고치면 밸런스·테마 조정) |
| `game.py` | `Game` | 메인 루프, 낮 타이머, 낮/밤 전환, 키 획득, 화면 전환, 사망/엔딩 처리 |
| `scenes.py` | `Scene` → `CenterScene`, `ZoneScene`, `TransitionScene`, `MenuScene`(→ `PauseScene`, `GraduationScene`), `EndScene` | 화면별 입력·업데이트·그리기 |
| `world.py` | `Maze`, `Zone` → `FinalZone`, `World` | 미로 생성(백트래킹)/맵 파일 읽기·BFS 길찾기, 건물별 아이템/괴물, 최종 스테이지 |
| `themes.py` | `Theme` → `CourtyardTheme` → `ZoneTileTheme`, `TileTheme`, `ImageTheme` | 미로 그리기 (건물+앞마당 / 타일 세트 / 미로 그림 통째로) |
| `entities.py` | `Entity` → `Player`, `Monster` → `Boss` | 체력·이동·공격, 괴물 AI(추적/배회/근접/독침), 보스(탈출구 지키기) |
| `items.py` | `Weapon` → `Spear`, `Bow` / `Pickup` → `WeaponPickup`, `PotionPickup` / `Key`, `Inventory` | 무기·아이템·키·인벤토리 |
| `projectiles.py` | `Projectile` → `Arrow`, `PoisonDart` | 화살·독침 |
| (과방 지도) | `hud.CenterMapSkin` | 메인 지도 디자인 그림 `assets/ui/center_design.png`의 배치대로 건물(`assets/buildings/`)·과방(`buildings/center_room.png`)·이름표 틀을 놓음. 색감은 디자인 그림 속 같은 건물의 색 분포에 자동으로 맞춤(`hud.match_tone`), 배경은 `settings.CENTER_TONE_BG`. 새 건물 그림 배경 지우기: `python tools/cut_background.py 그림 assets/buildings/이름.png`. 배경은 `settings.MAIN_BACKGROUND`(밤하늘·숲, HUD 뒤까지 화면 전체, `hud.screen_background`). 건물 영역은 `settings.CENTER_MAP_CROPS` |
| `buttons.py` | `SimpleButton` → `ZoomButton` | 9강 버튼 클래스 (normal/hover/active 상태, `handleEvent`, `draw`, 콜백). 과방 지도의 건물 그림: 마우스를 올리면 커지고 눌렀다 떼면 입장 |
| `devtools.py` | `DevTools` | 개발자 모드 단축키 (`settings.DEV_MODE`). `Game.step`이 입력을 먼저 넘김 |
| `hud.py` | `HudSkin` | 상단 HUD(목숨, 체력 10칸, 슬롯, 키 4칸, 낮 타이머, 전체 지도). 디자인 그림 `assets/ui/hud_design.png`을 틀로 쓰고 값만 그림 (그림 없으면 기본 HUD). ESC 일시정지·졸업 메뉴도 같은 알약 틀(`panel`, `pill`) 사용 |

### OOP 포인트
- **상속**: `Entity` → `Player`/`Monster` → `Boss`, `Zone` → `FinalZone`, `Weapon` → `Spear`/`Bow`, `Pickup` → 2종, `Scene` → `MenuScene` → `PauseScene`/`GraduationScene`
- **오버라이드**: `Boss`는 능력치(클래스 속성)와 `choose_step()`만 바꿔서 "탈출구를 지키는 강한 괴물"이 됨. `FinalZone`은 `pick_entrance()`/`build_maze()`만 바꿈
- **다형성**: `weapon.attack()`, `pickup.apply()`, `monster.choose_step()`, `scene.update()/draw()`를 같은 이름으로 호출해도 클래스마다 다르게 동작
- **추상 클래스**: `Weapon`, `Pickup`은 `ABC` + `@abstractmethod`
- **캡슐화**: 인벤토리 조작은 `Inventory` 메서드로만 (`add_weapon`, `add_key`, `has_key_for`, `select_slot`)

## 건물 미로 (현재: 4곳 모두 "건물 + 앞마당" 랜덤 미로)
- 크기 25 x 17칸 = **한 화면** (스크롤 없음). `COURTYARD_COLS/ROWS`를 화면보다 크게 하면 카메라가 따라가도록 코드는 남겨 둠 (`ZoneScene.update_camera`)
- 위쪽 4줄(`settings.BUILDING_BAND_ROWS`)에 그 건물 그림, 아래는 담장 두른 돌바닥 마당
- 미로: `Maze.courtyard()` — 2칸 간격 기둥 사이에 벽 조각을 랜덤으로 세움 (통로 1칸).
  **Union-Find**로 "이미 벽으로 이어진 두 기둥 사이엔 벽을 안 세움" → 벽이 고리를 못 만들어서 갇힌 곳이 절대 안 생김 (미로 하나 약 10ms).
  그다음 얇은 벽 7칸을 뚫어 돌아가는 길(고리)을 만듦(`Maze.open_loops`, 개수 `settings.COURTYARD_LOOPS`) → 길이 딱 하나뿐인 미로가 안 되게. 막다른 길 옆 벽부터 뚫어서 막다른 길도 줄어듦 (약 23 → 13개)
  4번 만들어 보고 입구(아래 가운데) → 탈출구(건물 바로 앞) 경로가 가장 긴 것을 고름 (한 화면 기준 약 25걸음). 새 게임마다 바뀜
- 조절 (`settings.py`): 크기 `COURTYARD_COLS/ROWS`, 통로 폭 `COURTYARD_STEP` (2 = 1칸 복잡 / 3 = 2칸 널찍), 벽 비율 `COURTYARD_WALL_DENSITY`, 적용 건물 `COURTYARD_ZONES`
- 그림 (`themes.py`, 건물별 등록은 `ZONE_THEMES`)
  - 4개 건물 모두 `ZoneTileTheme` (`CourtyardTheme` 상속) — 위쪽 건물 띠는 참고 그림 `tiles/campus_mazes.png`에서,
    마당은 64px 타일 세트 `assets/tiles/zones/` (library / student_hall / pond / dorm, 목록은 `manifest.json`)
    - 바닥은 `floor_main` 한 장으로 통일. 새 세트를 받으면 같은 구조로 `zones/` 폴더만 바꾸면 됨
    - 벽 칸: 아래가 길 → 벽 앞면 (기본 벽 `main_wall` 위주, 특수 벽·문 비율은 구역별: 기숙사 방문 70%, 명수당 이끼·연꽃 벽 45%) / 아래도 벽 → 기본 벽을 어둡게 (벽 윗부분)
    - 양옆이 벽인 앞면 중 일부는 **문**(`doors`)으로 표시. 지금은 그림만 문이고 충돌은 벽 그대로 (방에 들어가는 기능은 아직 없음)
    - **장식**(`decor`, 바닥 포함 한 칸 타일)은 **막다른 길**에 놓고, 그 칸은 못 지나감 (`Zone.place_decor`, 개수 `settings.DECOR_PER_ZONE`).
      막다른 길만 막아서 다른 길은 절대 끊기지 않음
  - **교수연구동(STAGE 2, 최종)**: `PROFESSOR_TILES` (`zones/professor/`) — 건물 띠 없이(`sheet=None, band_rows=0`) 25x17 랜덤 미로 전체를 복도 타일로.
    바닥 4종(기본 `floor_01` + 얼룩·금 20%), 기본 벽 `wall_plain` + 게시판·캐비닛·배관·명패·창문 25%, 연구실 문 30%,
    벽 앞면 양 끝은 `wall_end_left/right` 기둥. 장식 없음
    - **큰 칸 미로** (`settings.FINAL_CELL_SCALE = 3`, `Maze.big_cells`): 9x7 작은 미로를 칸마다 3배(96px)로 늘려 한 화면(25x17)에 맞게 자름 → 통로 폭이 보스 그림(100px)에 맞음.
      그림도 96px 타일로 그리고 벽 윗면은 평평한 지붕(`roof`). 이동·충돌은 그대로 32px 칸 단위. 1로 바꾸면 예전 일반 미로
    - 문 그림(`door_01~04`)도 벽 앞면에 섞어 씀(`doors_as_walls`). 플레이어 그림 1.5배(`FINAL_PLAYER_SCALE`),
      보스 그림 128px(`BOSS_SPRITE_SIZE`), 보스 원거리 공격 = 빙글 도는 흰 논문 종이(`projectiles.ThesisPaper`, 크기 `BOSS_PAPER_SIZE`)
  - 모든 미로는 `settings.MAP_BRIGHTNESS`(228/255)로 살짝 어둡게, 과방 지도는 `CENTER_MAP_DIM` 검은 막으로 살짝 어둡게 (눈 피로 줄이기)

## 건물 맵 직접 디자인하기 (선택)
- `COURTYARD_ZONES`에서 뺀 건물은 맵 파일을 씀. 맵 파일도 없으면 기본 랜덤 미로
- 맵 파일: `assets/maps/건물.txt` (가로 25 x 세로 17 글자), 등록: `settings.ZONE_MAP_FILES`
- 기호: `#` 벽, `.` 길, `H` 입구(과방 쪽 모서리), `E` 탈출구, `P` 화분, `T` 책상, `L` 조명 (장식은 못 지나감)
- 규칙: 바깥 테두리는 전부 벽 / 모든 길이 이어져 있어야 함
- 맵 파일이 없는 건물은 **랜덤 미로** (새 게임마다 바뀜)
- 다른 테마 (`themes.py`, 건물별 등록은 `ZONE_THEMES`. 지금은 안 쓰지만 `ZONE_THEMES`만 바꾸면 되돌릴 수 있음)
  - `TileTheme`: 벽·바닥 타일(64px PNG) 여러 장을 칸마다 섞어 깔기. 랜덤 미로에 사용
  - `CourtyardTheme`: 참고 그림 `tiles/campus_mazes.png`에서 바닥·벽 조각을 잘라 씀 (`LIBRARY_COURTYARD` 등, 예전 1·3번 그림)
  - `ImageTheme`: 미로 그림 한 장을 그대로 배경으로 (800x544로 줄여 저장), 벽/길은 맵 파일이 판정
    → 2. 기숙사 (`maps/dormitory.txt` + `tiles/dormitory_maze.png`, 학생회관과 같은 배치라 맵 공유)
    → 4. 학생회관 (`maps/student_hall.txt` + `tiles/student_hall_maze.png`)
  - 그림 미로의 맵 파일은 색으로 자동 판정 후 START→GOAL 연결을 확인해 만든 것. 그림과 반 칸 정도 어긋나는 곳은 맵 파일을 직접 고치면 됨
- 과방 지도의 건물 그림: `assets/buildings/건물.png` (배경 투명 PNG) → `settings.ZONE_BUILDING_IMAGES`, 가운데 과방 문은 `settings.CENTER_IMAGE`

## 현재 수치 (`settings.py`)
- 플레이어 체력 10, 목숨 3 / 괴물 체력 15 / **보스 체력 40**
- 창 3 데미지 + 1칸 넉백, 활 1 데미지(화살 10개, 활을 또 주우면 +10)
- 괴물 근접 3 (1.5초 쿨타임), 독침 2 (직선 7칸, 3초 쿨타임)
- 보스 근접 4 (1.2초), 독침 2 (직선 9칸, 1.6초), 9칸보다 멀어지면 탈출구 앞으로 복귀
- 낮 60 / 40 / 20 / 10초 (`DAY_DURATIONS`, 4일차부터 10초 고정) / 밤 무제한, 낮마다 건물별 창1·활1 추가, 물약도 건물마다 1개(`DAY_POTION_CHANCE`) (건물당 최대 12개 누적)
- 밸런스: 창 넉백 후 경직 없음(`KNOCKBACK_STUN`), 보스는 넉백 무시. 괴물 강화는 꺼둠(`MONSTER_HP_PER_DAY` = 0, 체력 15·근접 3), 괴물 잡으면 물약 +1(`KILL_REWARD_POTIONS`) (`MONSTER_HP_PER_DAY`, `MONSTER_DAMAGE_PER_DAY`). 보스 체력 45·근접 3, 체력 절반 아래면 분노(논문 1.1초마다, 이동 빨라짐, 붉게 변하고 발밑 붉은 기운 + "교수님이 분노했다!" 알림, `BOSS_ENRAGE_*`)

## 앞으로 붙일 것 (TODO)
- 밸런스 조정 (특히 최종 보스 난이도, 무기 파밍 양)
- 배경·플레이어·괴물 디자인 (`draw()` 메서드와 `Maze.render()`만 바꾸면 됨)
- 최종 보스·플레이어 그림 (괴물 그림은 `settings.MONSTER_SPRITES`, 크기는 `MONSTER_SPRITE_SIZE`)
- (완료) 무기·물약·화살 그림: `assets/items/`, 설정은 `settings.ITEM_SPRITES` (바닥 아이템, 날아가는 화살, 창 찌르기, HUD 칸)
- 게임 시작 / 엔딩 스토리 화면
- 효과음 / 배경음
- (보류) 전투 시 주인공 시점 카메라

## 테마
| 장소 | 괴물 |
|---|---|
| 중앙: 과방(교양관) | – (안전지대) |
| (괴물 그림) | 방향별 4장 `monsters/이름_down/up/left/right.png`. 움직이는(공격하는) 방향을 바라봄 (`Monster.face`, `sprite_path`) |
| 1. 도서관 | 책귀 (`monsters/book_*.png`) |
| 2. 학생회관 | BOO (`monsters/boo_*.png`) |
| 3. 명수당 | 물귀신 (`monsters/ghost_*.png`) |
| 4. 기숙사 | 경비아저씨 (`monsters/guard_*.png`) |
| 최종: 교수연구동 | 최종 보스 (`settings.BOSS_NAME`) |
