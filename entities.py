"""캐릭터: Entity(공통) -> Player(플레이어), Monster(괴물) -> Boss(최종 보스)."""
import math

import pygame

from settings import (TILE, HUD_HEIGHT, PLAYER_MAX_HP, PLAYER_LIVES, PLAYER_MOVE_DELAY,
                      POTION_HEAL_RATIO, MONSTER_MAX_HP, MONSTER_MOVE_DELAY,
                      MONSTER_DETECT_RANGE, MONSTER_MELEE_DAMAGE, MONSTER_MELEE_COOLDOWN,
                      MONSTER_RANGED_DAMAGE, MONSTER_RANGED_COOLDOWN, MONSTER_RANGED_RANGE,
                      BOSS_MAX_HP, BOSS_MOVE_DELAY, BOSS_DETECT_RANGE, BOSS_MELEE_DAMAGE,
                      BOSS_MELEE_COOLDOWN, BOSS_RANGED_DAMAGE, BOSS_RANGED_COOLDOWN,
                      BOSS_RANGED_RANGE, BOSS_ENRAGE_RATIO, BOSS_ENRAGE_RANGED_COOLDOWN,
                      BOSS_ENRAGE_MOVE_DELAY, POTION_COOLDOWN, MONSTER_HP_PER_DAY,
                      MONSTER_DAMAGE_PER_DAY, KNOCKBACK_STUN, BOSS_ENRAGE_TINT, BOSS_ENRAGE_MESSAGE,
                      BLUE, WHITE, RED, GREEN, MONSTER_COLOR, BOSS_COLOR, DARK_RED)
from settings import MONSTER_SPRITE_SIZE, PLAYER_CHARACTERS, PLAYER_SPRITE_SIZE, BOSS_SPRITES, BOSS_SPRITE_SIZE
from items import Inventory
from projectiles import PoisonDart, ThesisPaper
from themes import load_sprite

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Entity:
    """타일 좌표(x, y)와 체력을 가진 모든 캐릭터의 부모 클래스.
    바라보는 방향(facing)과 방향별 그림 고르기도 여기서 공통으로 처리한다 (Player, Monster 둘 다 사용)."""
    FACING_NAMES = {(0, 1): "down", (0, -1): "up", (-1, 0): "left", (1, 0): "right"}
    invincible = False      # True면 데미지를 안 받음 (개발자 모드 무적, devtools.py)
    hp_bar_width = TILE - 4  # 머리 위 체력바 길이 (Boss는 길게)

    def __init__(self, x, y, max_hp):
        self.x, self.y = x, y
        self.max_hp = max_hp
        self.hp = max_hp
        self.hurt_timer = 0.0   # 맞았을 때 깜빡임 효과
        self.facing = (0, 1)    # 바라보는 방향 (처음엔 앞모습)
        self.sprite = None      # 그림 경로, 또는 방향별 그림 {"down","up","left","right"}

    def face(self, dx, dy):
        """(dx, dy) 쪽을 바라보게. 대각선이면 더 큰 축 기준."""
        if dx == 0 and dy == 0:
            return
        if abs(dx) >= abs(dy):
            self.facing = (1 if dx > 0 else -1, 0)
        else:
            self.facing = (0, 1 if dy > 0 else -1)

    def sprite_path(self):
        """지금 방향에 맞는 그림 경로. 방향별 그림이 없으면 그림 한 장 그대로."""
        if isinstance(self.sprite, dict):
            return self.sprite.get(self.FACING_NAMES[self.facing]) or self.sprite.get("down")
        return self.sprite

    @property
    def alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        if amount <= 0 or not self.alive or self.invincible:
            return
        self.hp = max(0, self.hp - amount)
        self.hurt_timer = 0.2

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def update_timers(self, dt):
        self.hurt_timer = max(0.0, self.hurt_timer - dt)

    def world_center(self):
        return self.x * TILE + TILE / 2, self.y * TILE + TILE / 2

    def screen_center(self):
        wx, wy = self.world_center()
        return wx, wy + HUD_HEIGHT

    def draw_hp_bar(self, surf, top=None):
        """체력바. top: 캐릭터 그림 맨 윗줄 y (없으면 타일 위)."""
        cx, cy = self.screen_center()
        w = self.hp_bar_width
        x, y = cx - w / 2, (cy - TILE / 2 if top is None else top) - 6
        pygame.draw.rect(surf, DARK_RED, (x, y, w, 4))
        pygame.draw.rect(surf, GREEN, (x, y, w * self.hp / self.max_hp, 4))


class Player(Entity):
    def __init__(self, character="boy"):
        super().__init__(0, 0, PLAYER_MAX_HP)
        self.lives = PLAYER_LIVES
        self.inventory = Inventory()
        self.move_timer = 0.0
        self.potion_timer = 0.0   # 물약 쿨타임
        self.set_character(character)

    def set_character(self, key):
        """선택한 캐릭터(남/여)의 이름·그림·대체 색을 적용."""
        info = PLAYER_CHARACTERS[key]
        self.character = key
        self.sprite = info["sprites"]
        self.color = info["color"]

    def respawn(self):
        self.hp = self.max_hp
        self.hurt_timer = 0.0

    def update(self, dt):
        self.update_timers(dt)
        self.move_timer = max(0.0, self.move_timer - dt)
        self.potion_timer = max(0.0, self.potion_timer - dt)
        self.inventory.update(dt)

    def try_move(self, dx, dy, zone):
        """한 칸 이동. 성공하면 True."""
        if self.move_timer > 0:
            return False
        self.facing = (dx, dy)
        nx, ny = self.x + dx, self.y + dy
        if zone.maze.is_wall(nx, ny) or zone.monster_at(nx, ny):
            return False
        self.x, self.y = nx, ny
        self.move_timer = PLAYER_MOVE_DELAY
        return True

    def attack(self, target_pos, zone):
        weapon = self.inventory.current_weapon
        if weapon is None:
            return "무기가 없습니다! 미로에서 무기를 주우세요."
        return weapon.attack(self, target_pos, zone)

    def drink_potion(self):
        inv = self.inventory
        if inv.potions <= 0:
            return "물약이 없습니다."
        if self.hp >= self.max_hp:
            return "체력이 가득 찼습니다."
        if self.potion_timer > 0:
            return f"아직 물약을 마실 수 없다 ({math.ceil(self.potion_timer)}초)"
        inv.potions -= 1
        self.potion_timer = POTION_COOLDOWN
        self.heal(math.ceil(self.max_hp * POTION_HEAL_RATIO))
        return f"물약을 마셨다! (+{round(POTION_HEAL_RATIO * 100)}%)"

    def draw(self, surf, scale=1):
        """scale: 그림 배율 (최종 스테이지 큰 칸 미로에서는 1.5배). 충돌·이동은 그대로 한 칸."""
        cx, cy = self.screen_center()
        path = self.sprite_path()
        size = round(PLAYER_SPRITE_SIZE * scale)
        image = load_sprite(path, size, flash=self.hurt_timer > 0) if path else None
        if image:                                   # 바라보는 방향의 캐릭터 그림 (발을 타일 바닥에)
            surf.blit(image, image.get_rect(midbottom=(cx, cy + TILE / 2)))
        else:                                       # 그림이 없으면 동그라미 + 방향 점
            color = WHITE if self.hurt_timer > 0 else self.color
            pygame.draw.circle(surf, color, (cx, cy), TILE // 2 - 4)
            fx, fy = self.facing
            pygame.draw.circle(surf, WHITE, (cx + fx * 7, cy + fy * 7), 3)
        weapon = self.inventory.current_weapon
        if weapon:
            weapon.draw_effect(surf, self)


class Monster(Entity):
    """밤에 등장하는 괴물. 근접 공격 + 직선 시야에서 독침 발사.
    능력치는 클래스 속성이라, 자식 클래스(Boss)는 숫자만 덮어쓰면 된다."""
    max_hp = MONSTER_MAX_HP
    move_delay = MONSTER_MOVE_DELAY
    detect_range = MONSTER_DETECT_RANGE
    melee_damage = MONSTER_MELEE_DAMAGE
    melee_cooldown = MONSTER_MELEE_COOLDOWN
    ranged_damage = MONSTER_RANGED_DAMAGE
    ranged_cooldown = MONSTER_RANGED_COOLDOWN
    ranged_range = MONSTER_RANGED_RANGE
    color = MONSTER_COLOR
    size = TILE - 6
    sprite_size = MONSTER_SPRITE_SIZE   # 그림이 들어갈 최대 크기 (Boss는 더 크게)
    sprite_centered = False             # False: 발이 타일 바닥에 / True: 그림 가운데가 타일 가운데에 (큰 보스)
    projectile_cls = PoisonDart         # 원거리 공격 투사체 (Boss는 논문 종이)

    knockback_immune = False            # True면 창에 맞아도 안 밀려남 (Boss)

    def __init__(self, x, y, rng, name="괴물", sprite=None, level=0):
        """level: 며칠째 밤인지(0 = 1일차). 날마다 체력·근접 피해가 늘어난다."""
        super().__init__(x, y, self.max_hp + level * MONSTER_HP_PER_DAY)
        self.melee_damage = self.melee_damage + int(level * MONSTER_DAMAGE_PER_DAY)
        self.rng = rng
        self.name = name
        self.sprite = sprite   # 없으면(None) 사각형으로 그림
        self.move_timer = rng.uniform(0, self.move_delay)
        self.melee_timer = 0.0
        self.ranged_timer = self.ranged_cooldown
        self.announcement = None   # 화면에 띄울 한 줄 (Zone.update가 꺼내서 game.notify)

    def sprite_tint(self):
        """그림에 입힐 색. 기본은 없음 (Boss는 분노하면 붉게)."""
        return None

    def update(self, dt, zone, player):
        self.update_timers(dt)
        self.move_timer -= dt
        self.melee_timer -= dt
        self.ranged_timer -= dt

        distance = abs(self.x - player.x) + abs(self.y - player.y)

        # 1) 바로 옆이면 근접 공격 (쿨타임 있음)
        if distance == 1:
            self.face(player.x - self.x, player.y - self.y)          # 공격할 땐 플레이어 쪽을 봄
            if self.melee_timer <= 0:
                player.take_damage(self.melee_damage)
                self.melee_timer = self.melee_cooldown
            return

        # 2) 직선 시야에 들어오면 독침
        if self.ranged_timer <= 0 and self._has_line_of_sight(player, zone):
            mx, my = self.world_center()
            px, py = player.world_center()
            self.face(player.x - self.x, player.y - self.y)
            zone.projectiles.append(self.projectile_cls(mx, my, px - mx, py - my, self.ranged_damage))
            self.ranged_timer = self.ranged_cooldown

        # 3) 이동: 움직이는 방향을 바라봄
        if self.move_timer <= 0:
            self.move_timer = self.move_delay
            step = self.choose_step(zone, player)
            if step and step != (player.x, player.y) and not zone.monster_at(*step):
                self.face(step[0] - self.x, step[1] - self.y)
                self.x, self.y = step

    def choose_step(self, zone, player):
        """다음에 갈 칸. 가까우면 추적, 멀면 배회. (Boss가 오버라이드)"""
        step, path_len = zone.maze.next_step((self.x, self.y), (player.x, player.y))
        if step is not None and path_len <= self.detect_range:
            return step
        return self.wander_step(zone)

    def wander_step(self, zone):
        options = [(self.x + dx, self.y + dy) for dx, dy in DIRECTIONS
                   if not zone.maze.is_wall(self.x + dx, self.y + dy)]
        return self.rng.choice(options) if options else None

    def _has_line_of_sight(self, player, zone):
        if self.x == player.x:
            lo, hi = sorted((self.y, player.y))
            cells = [(self.x, y) for y in range(lo + 1, hi)]
        elif self.y == player.y:
            lo, hi = sorted((self.x, player.x))
            cells = [(x, self.y) for x in range(lo + 1, hi)]
        else:
            return False
        if len(cells) + 1 > self.ranged_range:
            return False
        return not any(zone.maze.is_wall(cx, cy) for cx, cy in cells)

    def knockback(self, direction, zone, player):
        if self.knockback_immune:
            return
        nx, ny = self.x + direction[0], self.y + direction[1]
        if zone.maze.is_wall(nx, ny) or zone.monster_at(nx, ny) or (nx, ny) == (player.x, player.y):
            return
        self.x, self.y = nx, ny
        if KNOCKBACK_STUN:
            self.move_timer = self.move_delay  # 밀려나면 잠깐 경직 (끄면 바로 다시 다가옴)

    def draw(self, surf, font=None):
        cx, cy = self.screen_center()
        top = cy - TILE / 2
        path = self.sprite_path()
        image = (load_sprite(path, self.sprite_size, flash=self.hurt_timer > 0, tint=self.sprite_tint())
                 if path else None)
        if image:
            # 발이 타일 바닥에 닿게 (키 큰 그림은 위로 삐져나옴)
            rect = (image.get_rect(center=(cx, cy)) if self.sprite_centered
                    else image.get_rect(midbottom=(cx, cy + TILE / 2)))
            rect.top = max(rect.top, HUD_HEIGHT)   # 맨 윗줄이라 HUD 밑으로 숨으면 미로 안으로 내려 그림 (큰 보스용)
            surf.blit(image, rect)
            top = min(top, rect.top)
            top = max(top, HUD_HEIGHT + 20)   # 맨 윗줄에 있어도 체력바·이름이 HUD에 가리지 않게 (그림 위에 겹쳐 그림)
        else:
            color = WHITE if self.hurt_timer > 0 else self.color
            rect = pygame.Rect(0, 0, self.size, self.size)
            rect.center = (cx, cy)
            pygame.draw.rect(surf, color, rect, border_radius=6)
            pygame.draw.circle(surf, RED, (cx - 5, cy - 3), 3)
            pygame.draw.circle(surf, RED, (cx + 5, cy - 3), 3)
        self.draw_hp_bar(surf, top)
        if font:   # 머리 위 이름표
            img = font.render(self.name, True, WHITE)
            surf.blit(img, img.get_rect(midbottom=(cx, top - 7)))


class Boss(Monster):
    """최종 보스. 더 강하고, 최종 탈출구 앞(home)을 지킨다."""
    max_hp = BOSS_MAX_HP
    move_delay = BOSS_MOVE_DELAY
    detect_range = BOSS_DETECT_RANGE
    melee_damage = BOSS_MELEE_DAMAGE
    melee_cooldown = BOSS_MELEE_COOLDOWN
    ranged_damage = BOSS_RANGED_DAMAGE
    ranged_cooldown = BOSS_RANGED_COOLDOWN
    ranged_range = BOSS_RANGED_RANGE
    color = BOSS_COLOR
    size = TILE - 2
    sprite_size = BOSS_SPRITE_SIZE
    sprite_centered = True              # 3칸 폭 통로(FINAL_CELL_SCALE) 가운데에 몸이 오게
    projectile_cls = ThesisPaper        # 교수님은 독침 대신 논문 종이를 던짐
    hp_bar_width = 90
    knockback_immune = True             # 보스는 창에 맞아도 안 밀려남

    def __init__(self, x, y, rng, name, sprite=BOSS_SPRITES):
        super().__init__(x, y, rng, name, sprite)
        self.home = (x, y)
        self.enraged = False
        self.rage_time = 0.0       # 분노한 뒤 흐른 시간 (붉은 기운 깜빡임용)

    def update(self, dt, zone, player):
        # 체력이 절반 아래면 분노: 더 빨리 움직이고 논문을 더 자주 던짐
        if not self.enraged and self.alive and self.hp <= self.max_hp * BOSS_ENRAGE_RATIO:
            self.enraged = True
            self.ranged_cooldown = BOSS_ENRAGE_RANGED_COOLDOWN
            self.move_delay = BOSS_ENRAGE_MOVE_DELAY
            self.ranged_timer = min(self.ranged_timer, self.ranged_cooldown)
            self.announcement = BOSS_ENRAGE_MESSAGE
        if self.enraged:
            self.rage_time += dt
        super().update(dt, zone, player)

    def sprite_tint(self):
        return BOSS_ENRAGE_TINT if self.enraged else None

    def draw(self, surf, font=None):
        if self.enraged:   # 발밑에 천천히 맥박 치는 붉은 기운 (초당 약 1번)
            pulse = 0.5 + 0.5 * math.sin(self.rage_time * 2 * math.pi)
            r = int(self.sprite_size * (0.42 + 0.06 * pulse))
            aura = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(aura, (220, 30, 30, int(70 + 60 * pulse)), (r, r), r)
            cx, cy = self.screen_center()
            surf.blit(aura, aura.get_rect(center=(cx, max(cy, HUD_HEIGHT + r))))
        super().draw(surf, font)

    def choose_step(self, zone, player):
        step, path_len = zone.maze.next_step((self.x, self.y), (player.x, player.y))
        if step is not None and path_len <= self.detect_range:
            return step                       # 가까우면 추적
        if (self.x, self.y) != self.home:     # 멀면 탈출구 앞으로 복귀
            return zone.maze.next_step((self.x, self.y), self.home)[0]
        return None
