"""투사체: 플레이어의 화살, 괴물의 독침, 보스(교수님)의 논문 종이."""
import math
import pygame

from settings import (TILE, HUD_HEIGHT, ARROW_SPEED, BOW_DAMAGE, DART_SPEED,
                      MONSTER_RANGED_DAMAGE, WHITE, PURPLE,
                      ITEM_SPRITES, ARROW_SPRITE_SIZE, ARROW_SPRITE_ANGLE, BOSS_PAPER_SIZE)
from themes import rotated_sprite


class Projectile:
    """직선으로 날아가다 벽이나 대상에 닿으면 사라지는 투사체 (월드 좌표 px 기준)."""

    def __init__(self, x, y, dx, dy, speed, damage, from_player, color, radius):
        length = math.hypot(dx, dy) or 1
        self.x, self.y = x, y
        self.vx, self.vy = dx / length * speed, dy / length * speed
        self.damage = damage
        self.from_player = from_player
        self.color = color
        self.radius = radius
        self.alive = True

    @property
    def tile(self):
        return int(self.x // TILE), int(self.y // TILE)

    def update(self, dt, zone, player):
        self.x += self.vx * dt
        self.y += self.vy * dt
        tx, ty = self.tile
        if zone.maze.is_wall(tx, ty):
            self.alive = False
            return
        if self.from_player:
            target = zone.monster_at(tx, ty)
        else:
            target = player if (player.x, player.y) == (tx, ty) else None
        if target is not None:
            target.take_damage(self.damage)
            self.alive = False

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y) + HUD_HEIGHT), self.radius)


class Arrow(Projectile):
    def __init__(self, x, y, dx, dy):
        super().__init__(x, y, dx, dy, ARROW_SPEED, BOW_DAMAGE, True, WHITE, 3)

    def draw(self, surf):
        # 화살 그림을 날아가는 방향으로 돌려서 그림 (화면 y는 아래가 +라서 부호 반전)
        heading = math.degrees(math.atan2(-self.vy, self.vx))
        img = rotated_sprite(ITEM_SPRITES["arrow"], ARROW_SPRITE_SIZE, heading - ARROW_SPRITE_ANGLE)
        if img:
            surf.blit(img, img.get_rect(center=(self.x, self.y + HUD_HEIGHT)))
            return
        # 그림이 없으면 진행 방향으로 짧은 선
        speed = math.hypot(self.vx, self.vy) or 1
        tail = (self.x - self.vx / speed * 10, self.y - self.vy / speed * 10 + HUD_HEIGHT)
        pygame.draw.line(surf, self.color, tail, (self.x, self.y + HUD_HEIGHT), 2)


class PoisonDart(Projectile):
    def __init__(self, x, y, dx, dy, damage=MONSTER_RANGED_DAMAGE):
        super().__init__(x, y, dx, dy, DART_SPEED, damage, False, PURPLE, 4)


class ThesisPaper(PoisonDart):
    """보스(교수님)의 원거리 공격: 빙글빙글 도는 흰 논문 종이. 판정은 독침과 같고 그림만 다름."""
    SPIN = 360                      # 초당 회전 각도
    _base = None                    # 종이 그림 (처음 한 번만 그려 두고 돌려서 씀)

    def __init__(self, x, y, dx, dy, damage=MONSTER_RANGED_DAMAGE):
        super().__init__(x, y, dx, dy, damage)
        self.angle = 0.0

    def update(self, dt, zone, player):
        self.angle = (self.angle + self.SPIN * dt) % 360
        super().update(dt, zone, player)

    @classmethod
    def paper(cls):
        if cls._base is None:
            h = BOSS_PAPER_SIZE
            w = round(h * 0.78)                              # A4 비율
            img = pygame.Surface((w, h), pygame.SRCALPHA)
            fold = max(4, w // 4)                            # 오른쪽 위 접힌 귀퉁이
            body = [(0, 0), (w - fold, 0), (w - 1, fold), (w - 1, h - 1), (0, h - 1)]
            pygame.draw.polygon(img, (248, 248, 242), body)
            pygame.draw.polygon(img, (205, 205, 215), [(w - fold, 0), (w - fold, fold), (w - 1, fold)])
            pygame.draw.polygon(img, (120, 120, 135), body, 1)
            pygame.draw.line(img, (40, 40, 60), (3, 4), (w - fold - 2, 4), 2)      # 제목
            for i, yy in enumerate(range(9, h - 3, 3)):                          # 본문 줄
                end = w - 4 if i % 3 != 2 else w // 2
                pygame.draw.line(img, (150, 150, 165), (3, yy), (end, yy), 1)
            cls._base = img
        return cls._base

    def draw(self, surf):
        img = pygame.transform.rotate(self.paper(), self.angle)
        surf.blit(img, img.get_rect(center=(self.x, self.y + HUD_HEIGHT)))
