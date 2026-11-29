"""개발자 모드: 테스트할 때 스테이지를 건너뛰거나 원하는 곳으로 바로 이동하는 단축키.

settings.DEV_MODE = True일 때만 동작 (발표·배포용 .exe 만들 땐 False로).
Game.step()이 키/마우스 입력을 먼저 DevTools에 넘기고, 여기서 쓴 입력은 게임 화면에 전달하지 않는다.

  F1        단축키 도움말 켜기/끄기
  F2        무적 (체력이 줄지 않음)
  F3        다음 키 1개 얻기
  F4        무기·물약 지급 (창, 활+화살, 물약 3)
  F5        STAGE 2(교수연구동)로 바로 (키 4개 자동 지급)
  F6        지금 구역의 괴물·보스 전부 처치
  F7        낮 <-> 밤 바꾸기
  F8        지금 구역 탈출구로 순간이동
  F9        졸업(진로 선택) 화면으로 바로
  Ctrl+1~4  1 도서관 / 2 학생회관 / 3 명수당 / 4 기숙사 로 바로 입장
  Ctrl+0    과방(중앙 지도)으로
  Ctrl+클릭  미로 안 클릭한 칸으로 순간이동
"""
import pygame

from settings import ZONE_COUNT, ZONE_NAMES, TILE, SCREEN_W, HUD_HEIGHT, WHITE, YELLOW
from items import Key, Spear, Bow
from hud import draw_text

HELP_LINES = [
    "[개발자 모드]  F1 도움말 끄기",
    "F2 무적   F3 키 +1   F4 무기·물약",
    "F5 STAGE 2(교수연구동)   F6 괴물·보스 처치",
    "F7 낮/밤   F8 탈출구로   F9 졸업 화면",
    "Ctrl+1~4 건물 입장   Ctrl+0 과방   Ctrl+클릭 순간이동",
]


class DevTools:
    def __init__(self, game):
        self.game = game
        self.god = False
        self.show_help = False         # 처음엔 오른쪽 위 'DEV' 표시만, F1로 도움말
        self.keys = {
            pygame.K_F1: self.toggle_help,
            pygame.K_F2: self.toggle_god,
            pygame.K_F3: self.give_key,
            pygame.K_F4: self.give_gear,
            pygame.K_F5: self.go_final,
            pygame.K_F6: self.kill_all,
            pygame.K_F7: self.toggle_day_night,
            pygame.K_F8: self.go_exit,
            pygame.K_F9: self.game.graduate,
        }

    # ---------- 입력 ----------
    def handle_event(self, event):
        """개발자 단축키면 실행하고 True (게임 화면에는 안 넘김)."""
        ctrl = pygame.key.get_mods() & pygame.KMOD_CTRL
        if event.type == pygame.KEYDOWN:
            if event.key in self.keys:
                self.keys[event.key]()
                return True
            if ctrl and pygame.K_0 <= event.key <= pygame.K_0 + ZONE_COUNT:
                self.go_zone(event.key - pygame.K_0)
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and ctrl:
            self.teleport_to(event.pos)
            return True
        return False

    def update(self):
        self.game.player.invincible = self.god      # 플레이어가 새로 만들어져도(처음부터 다시) 유지

    # ---------- 도우미 ----------
    def _zone_scene(self):
        """지금 화면이 미로(ZoneScene)면 그 화면, 아니면 None."""
        from scenes import ZoneScene
        return self.game.scene if isinstance(self.game.scene, ZoneScene) else None

    def _give_all_keys(self):
        for zid in range(1, ZONE_COUNT + 1):
            self.game.player.inventory.add_key(Key(zid))

    # ---------- 단축키 기능 ----------
    def toggle_help(self):
        self.show_help = not self.show_help

    def toggle_god(self):
        self.god = not self.god
        self.game.notify(f"[DEV] 무적 {'ON' if self.god else 'OFF'}")

    def give_key(self):
        inv = self.game.player.inventory
        missing = [z for z in range(1, ZONE_COUNT + 1) if not inv.has_key_for(z)]
        if not missing:
            self.game.notify("[DEV] 키는 이미 다 있다 (F5: 교수연구동)")
            return
        inv.add_key(Key(missing[0]))
        self.game.notify(f"[DEV] {ZONE_NAMES.get(missing[0])} 키 획득 ({inv.key_count}/{ZONE_COUNT})")

    def give_gear(self):
        inv = self.game.player.inventory
        inv.add_weapon(Spear())
        inv.add_weapon(Bow(arrows=30))
        inv.potions += 3
        self.game.notify("[DEV] 창·활(화살 30)·물약 3 지급")

    def go_final(self):
        g = self.game
        self._give_all_keys()
        g.is_night = False
        g.enter_final_stage()

    def go_zone(self, zone_id):
        g = self.game
        if zone_id == 0:
            g.return_to_center()
        else:
            g.enter_zone(zone_id)

    def kill_all(self):
        scene = self._zone_scene()
        if not scene or not scene.zone.monsters:
            self.game.notify("[DEV] 이 화면엔 처치할 괴물이 없다")
            return
        for m in scene.zone.monsters:
            m.hp = 0                 # 다음 프레임 zone.update()가 정상 처치로 처리 (키·탈출구 그대로)

    def toggle_day_night(self):
        g = self.game
        if g.is_night:
            g.start_day("[DEV] 낮으로 바꿈")
        else:
            g.start_night()

    def go_exit(self):
        scene = self._zone_scene()
        if not scene:
            self.game.notify("[DEV] 미로 안에서만 쓸 수 있다")
            return
        zone, p = scene.zone, self.game.player
        if not zone.exit_open and not zone.is_final:
            zone.exit_open = True    # 일반 건물은 탈출구가 숨겨져 있으니 열어 줌 → 밟으면 교수연구동
        p.x, p.y = zone.exit_door
        scene.on_player_moved()

    def teleport_to(self, screen_pos):
        scene = self._zone_scene()
        if not scene:
            return
        wx, wy = scene.to_world(screen_pos)
        tx, ty = int(wx // TILE), int(wy // TILE)
        if scene.zone.maze.is_wall(tx, ty):
            self.game.notify("[DEV] 벽으로는 이동 못 함")
            return
        p = self.game.player
        p.x, p.y = tx, ty
        scene.on_player_moved()

    # ---------- 그리기 ----------
    def draw(self, surf):
        font = self.game.font_small
        tag = "DEV" + (" · 무적" if self.god else "") + ("" if self.show_help else " · F1 도움말")
        img = font.render(tag, True, YELLOW)
        surf.blit(img, img.get_rect(topright=(SCREEN_W - 8, HUD_HEIGHT + 8)))
        if not self.show_help:
            return
        w = max(font.size(line)[0] for line in HELP_LINES) + 20
        h = len(HELP_LINES) * 20 + 12
        box = pygame.Surface((w, h), pygame.SRCALPHA)
        box.fill((0, 0, 0, 170))
        x, y = 8, HUD_HEIGHT + 8
        surf.blit(box, (x, y))
        for i, line in enumerate(HELP_LINES):
            draw_text(surf, font, line, (x + 10, y + 6 + i * 20), YELLOW if i == 0 else WHITE)
