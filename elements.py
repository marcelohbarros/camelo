import pygame as pg
from window import GRID_SIZE, BLACK, BLUE, RED, WIDTH, HEIGHT
import game

# --- Player Properties ---
PLAYER_ACC = 1
PLAYER_FRICTION = -0.12
PLAYER_GRAVITY = 0.8
PLAYER_JUMP = 20

class Player(pg.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Sized to fit the grid cell
        self.image = pg.Surface((GRID_SIZE, GRID_SIZE))
        self.image.fill(BLACK)
        self.rect = self.image.get_rect()
        self.game = game.game
        
        self.pos = pg.math.Vector2(x, y)
        self.vel = pg.math.Vector2(0, 0)
        self.acc = pg.math.Vector2(0, 0)
        self.ignored_platforms = set()
        self.standing_platform = None

    def jump(self, blocks, platforms):
        self.rect.midbottom = self.pos
        ground_check = self.rect.move(0, 1)
        on_block = any(
            ground_check.colliderect(block.rect) and self.rect.bottom <= block.rect.top
            for block in blocks
        )
        on_platform = any(
            ground_check.colliderect(platform.rect)
            and self.rect.bottom <= platform.rect.top
            and platform not in self.ignored_platforms
            for platform in platforms
        )
        if on_block or on_platform:
            self.vel.y = -PLAYER_JUMP

    def handle_inputs(self, events, blocks, platforms):
        for event in events:
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                self.jump(blocks, platforms)
            elif event.type == pg.KEYDOWN and event.key == pg.K_DOWN:
                self.drop_through_platform(platforms)

        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT]:
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_RIGHT]:
            self.acc.x = PLAYER_ACC

    def drop_through_platform(self, platforms):
        self.rect.midbottom = self.pos
        for platform in platforms:
            overlaps_horizontally = (
                self.rect.right > platform.rect.left
                and self.rect.left < platform.rect.right
            )
            standing_on_platform = (
                platform is self.standing_platform
                or 0 <= self.pos.y - platform.rect.top <= 2
            )
            if overlaps_horizontally and standing_on_platform:
                self.ignored_platforms.add(platform)
                self.standing_platform = None
                self.pos.y = platform.rect.top + 1
                self.vel.y = max(self.vel.y, 1)
                return

    def update(self, events, blocks, platforms):
        self.acc = pg.math.Vector2(0, PLAYER_GRAVITY)
        self.handle_inputs(events, blocks, platforms)

        # Apply friction
        self.acc.x += self.vel.x * PLAYER_FRICTION

        # Equations of motion
        self.vel.x += self.acc.x
        self.pos.x += self.vel.x + 0.5 * self.acc.x        

        previous_bottom = self.pos.y
        self.vel.y += self.acc.y
        self.pos.y += self.vel.y + 0.5 * self.acc.y

        self.handle_block_collisions(blocks, previous_bottom)
        self.handle_platform_collisions(platforms, previous_bottom)
        
        # Level boundaries check
        if self.pos.x - self.rect.width / 2 < 0:
            self.pos.x = self.rect.width / 2
            self.vel.x = 0
        
        # The player's position is relative to the screen, so we need to check against the camera
        if self.game.state.camera_x + self.pos.x + self.rect.width / 2 > self.game.state.level_width:
            self.pos.x = self.game.state.level_width - self.game.state.camera_x - self.rect.width / 2
            self.vel.x = 0

    def handle_block_collisions(self, blocks, previous_bottom):
        # Check horizontal movement at the previous vertical position so the
        # floor cannot be mistaken for a wall while the player is falling.
        self.rect.midbottom = (self.pos.x, previous_bottom)
        hits = pg.sprite.spritecollide(self, blocks, False)
        if hits:
            if self.vel.x > 0:
                self.pos.x = hits[0].rect.left - self.rect.width / 2
            if self.vel.x < 0:
                self.pos.x = hits[0].rect.right + self.rect.width / 2
            self.vel.x = 0
            self.rect.centerx = self.pos.x

        # Vertical collision
        self.rect.midbottom = self.pos
        hits = pg.sprite.spritecollide(self, blocks, False)
        if hits:
            if self.vel.y > 0: # Falling down
                self.pos.y = hits[0].rect.top
                self.vel.y = 0
            elif self.vel.y < 0: # Jumping up
                self.pos.y = hits[0].rect.bottom + self.rect.height
                self.vel.y = 0
            self.rect.midbottom = self.pos

    def handle_platform_collisions(self, platforms, previous_bottom):
        self.rect.midbottom = self.pos
        self.ignored_platforms.intersection_update(platforms)
        self.ignored_platforms = {
            platform
            for platform in self.ignored_platforms
            if self.rect.top < platform.rect.bottom
        }
        self.standing_platform = None

        if self.vel.y <= 0:
            if self.vel.y == 0:
                for platform in platforms:
                    if (
                        platform not in self.ignored_platforms
                        and abs(self.pos.y - platform.rect.top) <= 1
                        and self.rect.right > platform.rect.left
                        and self.rect.left < platform.rect.right
                    ):
                        self.standing_platform = platform
                        return
            return

        for platform in platforms:
            if platform in self.ignored_platforms:
                continue

            crossed_platform_top = (
                previous_bottom <= platform.rect.top
                and self.pos.y >= platform.rect.top
            )
            overlaps_horizontally = (
                self.rect.right > platform.rect.left
                and self.rect.left < platform.rect.right
            )
            if crossed_platform_top and overlaps_horizontally:
                self.pos.y = platform.rect.top
                self.vel.y = 0
                self.standing_platform = platform
                self.rect.midbottom = self.pos
                return


class Block(pg.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pg.Surface((w, h))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Platform(pg.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pg.Surface((w, h))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y