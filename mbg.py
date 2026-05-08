"""
MBG IPB UNIVERSITY - Game Python (Pygame)
==========================================
Cara install: pip install pygame
Cara jalankan: python mbg_ipb_game.py

Kontrol:
  - SPACE / Klik kiri : Lompat
  - ESC               : Keluar

Aturan:
  - Makan makanan bergizi (hijau) → SKOR naik, NUTRISI bertambah
  - Makan makanan berbahaya (merah) → KERACUNAN, nyawa berkurang
  - Kumpulkan 10 nutrisi → naik LEVEL (musuh makin cepat)
  - 3 nyawa, habis → GAME OVER
"""

import pygame
import random
import math
import sys

pygame.init()

# ── Layar & konstanta ──────────────────────────────────────────────────────────
W, H = 800, 480
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("MBG IPB University - Makan Bergizi Gratis")
clock = pygame.time.Clock()
FPS = 60

# ── Warna ─────────────────────────────────────────────────────────────────────
SKY_TOP    = (135, 206, 235)
SKY_BOT    = (176, 226, 255)
GRASS_TOP  = (86, 168, 54)
GRASS_BOT  = (60, 120, 30)
GROUND_COL = (194, 154, 108)
WHITE      = (255, 255, 255)
BLACK      = (0,   0,   0)
RED        = (200, 30,  30)
DARK_RED   = (139, 0,   0)
GREEN      = (34,  180, 34)
DARK_GREEN = (20,  120, 20)
YELLOW     = (255, 215, 0)
BROWN      = (101, 67,  33)
GRAY       = (150, 150, 150)
LIGHT_GRAY = (210, 210, 210)
ORANGE     = (255, 140, 0)
PURPLE     = (148, 0,  211)
TEAL       = (0,  128, 128)

# ── Font ──────────────────────────────────────────────────────────────────────
try:
    font_big   = pygame.font.SysFont("couriernew", 32, bold=True)
    font_med   = pygame.font.SysFont("couriernew", 20, bold=True)
    font_small = pygame.font.SysFont("couriernew", 14, bold=True)
    font_hud   = pygame.font.SysFont("couriernew", 16, bold=True)
except:
    font_big   = pygame.font.SysFont(None, 36)
    font_med   = pygame.font.SysFont(None, 22)
    font_small = pygame.font.SysFont(None, 16)
    font_hud   = pygame.font.SysFont(None, 18)

# ── Ground & Platform ─────────────────────────────────────────────────────────
GROUND_Y  = H - 100   # y permukaan tanah
PLAYER_H  = 60
PLAYER_W  = 30

# ── Makanan ───────────────────────────────────────────────────────────────────
FOODS_GOOD = [
    {"name": "Nasi", "emoji": "🍚", "char": "N", "color": (255,255,240), "border": (200,200,180)},
    {"name": "Tempe", "emoji": "🟤", "char": "T", "color": (180,120,60), "border": (120,80,30)},
    {"name": "Sayur", "emoji": "🥦", "char": "S", "color": (60,180,60), "border": (30,130,30)},
    {"name": "Buah", "emoji": "🍎", "char": "B", "color": (220,50,50), "border": (160,20,20)},
    {"name": "Tahu", "emoji": "🟡", "char": "H", "color": (255,220,100), "border": (200,160,50)},
    {"name": "Ikan", "emoji": "🐟", "char": "I", "color": (100,180,255), "border": (50,120,200)},
    {"name": "Telur", "emoji": "🥚", "char": "E", "color": (255,245,220), "border": (200,190,160)},
]
FOODS_BAD = [
    {"name": "Junk Food", "emoji": "🍔", "char": "J", "color": (255,140,0), "border": (180,80,0)},
    {"name": "Racun",     "emoji": "☠️",  "char": "R", "color": (148,0,211), "border": (80,0,140)},
    {"name": "Es Krim",   "emoji": "🍦", "char": "X", "color": (200,0,100), "border": (140,0,60)},
    {"name": "Kerupuk",   "emoji": "🍟", "char": "K", "color": (255,100,50), "border": (180,50,0)},
]

# ── Helper: gambar background IPB ─────────────────────────────────────────────
def draw_background(scroll_x):
    # Langit gradasi
    for y in range(int(H * 0.6)):
        ratio = y / (H * 0.6)
        r = int(SKY_TOP[0] + (SKY_BOT[0]-SKY_TOP[0])*ratio)
        g = int(SKY_TOP[1] + (SKY_BOT[1]-SKY_TOP[1])*ratio)
        b = int(SKY_TOP[2] + (SKY_BOT[2]-SKY_TOP[2])*ratio)
        pygame.draw.line(screen, (r,g,b), (0,y), (W,y))

    # Matahari
    pygame.draw.circle(screen, YELLOW, (W-80, 60), 35)
    pygame.draw.circle(screen, (255,255,200,80), (W-80, 60), 50)

    # Awan
    clouds = [(100, 60), (300, 40), (550, 70), (720, 50)]
    for cx, cy in clouds:
        rx = int((cx - scroll_x * 0.08) % (W + 100))
        draw_cloud(rx, cy)

    # Gedung Rektorat IPB (parallax lambat)
    bx = int((400 - scroll_x * 0.12) % (W + 300) - 150)
    draw_ipb_rektorat(bx, int(H * 0.05))

    # Pohon-pohon background
    tree_positions = [50, 200, 380, 520, 680, 830, 980, 1100]
    for tx in tree_positions:
        rx = int((tx - scroll_x * 0.25) % (W + 160) - 80)
        draw_tree(rx, GROUND_Y, 50, 70)

    # Rumput (tanah atas)
    grass_rect = pygame.Rect(0, GROUND_Y, W, 18)
    pygame.draw.rect(screen, GRASS_TOP, grass_rect)
    pygame.draw.rect(screen, GRASS_BOT, pygame.Rect(0, GROUND_Y+18, W, 5))

    # Tanah
    ground_rect = pygame.Rect(0, GROUND_Y+23, W, H - GROUND_Y - 23)
    pygame.draw.rect(screen, GROUND_COL, ground_rect)

    # Garis path/jalan
    road_y = GROUND_Y + 30
    for i in range(0, W, 60):
        dash_x = int((i - scroll_x * 0.5) % W)
        pygame.draw.rect(screen, (230,200,150), (dash_x, road_y, 35, 4))

def draw_cloud(cx, cy):
    for dx, dy, r in [(0,0,22),(18,-6,18),(-18,-6,16),(32,2,14),(-32,2,14)]:
        pygame.draw.circle(screen, WHITE, (cx+dx, cy+dy), r)

def draw_tree(x, ground_y, w, h):
    # Batang
    pygame.draw.rect(screen, BROWN, (x - w//8, ground_y - h//2, w//4, h//2))
    # Daun (3 lingkaran)
    pygame.draw.circle(screen, (34,120,34), (x, ground_y - h//2 - 10), w//2)
    pygame.draw.circle(screen, (50,160,50), (x - w//3, ground_y - h//2), w//3)
    pygame.draw.circle(screen, (50,160,50), (x + w//3, ground_y - h//2), w//3)

def draw_ipb_rektorat(x, y):
    """Sketsa Gedung Rektorat IPB - atap merah segitiga"""
    bw, bh = 180, 120
    # Bangunan utama
    pygame.draw.rect(screen, LIGHT_GRAY, (x, y+bh//2, bw, bh))
    # Garis lantai
    for i in range(1,4):
        pygame.draw.line(screen, GRAY, (x, y+bh//2+i*bh//4), (x+bw, y+bh//2+i*bh//4), 1)
    # Jendela
    for row in range(3):
        for col in range(5):
            wx = x + 15 + col*33
            wy = y + bh//2 + 8 + row*(bh//4)
            pygame.draw.rect(screen, (150,200,255), (wx, wy, 18, 14))
            pygame.draw.rect(screen, GRAY, (wx, wy, 18, 14), 1)
    # Atap segitiga merah khas IPB
    pts = [(x, y+bh//2), (x+bw, y+bh//2), (x+bw//2, y)]
    pygame.draw.polygon(screen, DARK_RED, pts)
    pygame.draw.polygon(screen, (160,0,0), pts, 3)
    # Menara kecil
    pygame.draw.rect(screen, DARK_RED, (x+bw//2-8, y-20, 16, 25))
    # Logo IPB (lingkaran biru)
    pygame.draw.circle(screen, (0,80,160), (x+bw//2, y+bh//2+10), 10)
    pygame.draw.circle(screen, WHITE, (x+bw//2, y+bh//2+10), 10, 2)
    # Tulisan kecil
    lbl = font_small.render("IPB", True, WHITE)
    screen.blit(lbl, (x+bw//2 - lbl.get_width()//2, y+bh - 10))

# ── Gambar karakter mahasiswa IPB ─────────────────────────────────────────────
def draw_player(x, y, frame, poisoned):
    color_body = (30,100,30) if not poisoned else PURPLE
    color_skin = (255,220,185) if not poisoned else (180,100,200)
    # Kaki (animasi berjalan)
    leg_offset = int(math.sin(frame * 0.3) * 8)
    pygame.draw.rect(screen, (20,60,20), (x+6, y+40, 8, 20+leg_offset))
    pygame.draw.rect(screen, (20,60,20), (x+16, y+40, 8, 20-leg_offset))
    # Sepatu
    pygame.draw.ellipse(screen, BLACK, (x+2, y+58+leg_offset, 14, 8))
    pygame.draw.ellipse(screen, BLACK, (x+14, y+58-leg_offset, 14, 8))
    # Badan (jas hijau IPB)
    pygame.draw.rect(screen, color_body, (x+4, y+22, PLAYER_W-8, 22))
    # Dasi kuning
    pts = [(x+14,y+22),(x+17,y+22),(x+15,y+36)]
    pygame.draw.polygon(screen, YELLOW, pts)
    # Kepala
    pygame.draw.circle(screen, color_skin, (x+PLAYER_W//2, y+14), 14)
    # Topi wisuda
    pygame.draw.rect(screen, BLACK, (x+3, y+4, PLAYER_W-6, 5))
    pygame.draw.rect(screen, BLACK, (x+8, y-2, PLAYER_W-16, 8))
    pygame.draw.circle(screen, YELLOW, (x+PLAYER_W//2, y+2), 3)
    # Mata
    eye_color = RED if poisoned else BLACK
    pygame.draw.circle(screen, eye_color, (x+10, y+13), 3)
    pygame.draw.circle(screen, eye_color, (x+20, y+13), 3)
    # Mulut
    if poisoned:
        pygame.draw.arc(screen, RED, (x+9, y+18, 12, 6), 0, math.pi, 2)
    else:
        pygame.draw.arc(screen, BROWN, (x+9, y+18, 12, 6), math.pi, 2*math.pi, 2)
    # Tangan
    hand_swing = int(math.sin(frame * 0.3) * 6)
    pygame.draw.line(screen, color_skin, (x+4, y+28), (x-4, y+36-hand_swing), 4)
    pygame.draw.line(screen, color_skin, (x+PLAYER_W-4, y+28), (x+PLAYER_W+4, y+36+hand_swing), 4)

# ── Gambar makanan ────────────────────────────────────────────────────────────
def draw_food(item, x, y, size=30, bounce=0):
    by = y - bounce
    pygame.draw.circle(screen, item["border"], (x, by), size//2+3)
    pygame.draw.circle(screen, item["color"], (x, by), size//2)
    lbl = font_med.render(item["char"], True, BLACK)
    screen.blit(lbl, (x - lbl.get_width()//2, by - lbl.get_height()//2))
    name_lbl = font_small.render(item["name"], True, BLACK)
    screen.blit(name_lbl, (x - name_lbl.get_width()//2, by + size//2 + 2))

# ── HUD ───────────────────────────────────────────────────────────────────────
def draw_hud(score, level, lives, nutrisi, max_nutrisi):
    hud_bg = pygame.Surface((W, 44), pygame.SRCALPHA)
    hud_bg.fill((0,0,0,160))
    screen.blit(hud_bg, (0,0))

    # IPB branding
    ipb = font_hud.render("🌾 MBG IPB UNIVERSITY", True, YELLOW)
    screen.blit(ipb, (10, 12))

    # Skor
    sc = font_hud.render(f"SKOR: {score}", True, WHITE)
    screen.blit(sc, (W//2 - 120, 12))

    # Level
    lv = font_hud.render(f"LVL: {level}", True, (100,255,100))
    screen.blit(lv, (W//2 + 10, 12))

    # Nyawa
    hearts = "❤️" * lives + "🖤" * (3-lives)
    lv2 = font_hud.render(f"{hearts}", True, RED)
    screen.blit(lv2, (W - 160, 10))

    # Bar nutrisi
    bar_x, bar_y, bar_w, bar_h = 10, H-28, 200, 14
    pygame.draw.rect(screen, (50,50,50), (bar_x, bar_y, bar_w, bar_h), border_radius=7)
    fill_w = int(bar_w * nutrisi / max_nutrisi)
    if fill_w > 0:
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, fill_w, bar_h), border_radius=7)
    pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2, border_radius=7)
    lbl = font_small.render(f"NUTRISI: {nutrisi}/{max_nutrisi}", True, WHITE)
    screen.blit(lbl, (bar_x + bar_w + 8, bar_y))

# ── Efek partikel ─────────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color, text=""):
        self.x = x + random.randint(-10,10)
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-4, -1)
        self.color = color
        self.life = 50
        self.text = text
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1
    def draw(self):
        if self.text:
            alpha = max(0, min(255, int(self.life * 5)))
            lbl = font_med.render(self.text, True, self.color)
            lbl.set_alpha(alpha)
            screen.blit(lbl, (int(self.x), int(self.y)))
        else:
            r = max(1, int(self.life / 10))
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)

# ── Layar overlay ────────────────────────────────────────────────────────────
def draw_overlay(title, subtitle, color=YELLOW):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0,0,0,180))
    screen.blit(overlay, (0,0))

    t = font_big.render(title, True, color)
    screen.blit(t, (W//2 - t.get_width()//2, H//2 - 60))

    s = font_med.render(subtitle, True, WHITE)
    screen.blit(s, (W//2 - s.get_width()//2, H//2))

    ipb = font_med.render("Institut Pertanian Bogor", True, (100,200,100))
    screen.blit(ipb, (W//2 - ipb.get_width()//2, H//2 + 40))

# ── Kelas Item Makanan (di dunia) ─────────────────────────────────────────────
class FoodItem:
    SIZE = 30
    def __init__(self, x, speed, good):
        self.x = x
        self.y = GROUND_Y - self.SIZE//2 - 10
        self.speed = speed
        self.good = good
        self.data = random.choice(FOODS_GOOD if good else FOODS_BAD)
        self.bounce_t = random.uniform(0, math.pi*2)
        self.collected = False

    def update(self):
        self.x -= self.speed
        self.bounce_t += 0.08

    def draw(self, scroll_x):
        sx = self.x - scroll_x
        bounce = int(abs(math.sin(self.bounce_t)) * 6)
        if -40 < sx < W + 40:
            draw_food(self.data, sx, self.y, self.SIZE, bounce)
            # Aura untuk makanan buruk
            if not self.good:
                alpha_pulse = int(abs(math.sin(self.bounce_t * 2)) * 80 + 30)
                s = pygame.Surface((self.SIZE+20, self.SIZE+20), pygame.SRCALPHA)
                pygame.draw.circle(s, (255,0,0,alpha_pulse), (self.SIZE//2+10,self.SIZE//2+10), self.SIZE//2+8)
                screen.blit(s, (sx - self.SIZE//2 - 10, self.y - self.SIZE//2 - 10))

    def rect(self, scroll_x):
        sx = self.x - scroll_x
        return pygame.Rect(sx - self.SIZE//2, self.y - self.SIZE//2, self.SIZE, self.SIZE)

# ── Main Game ─────────────────────────────────────────────────────────────────
def main():
    # State awal
    score = 0
    level = 1
    lives = 3
    nutrisi = 0
    MAX_NUTRISI = 10

    px = 100              # posisi player di dunia
    py = GROUND_Y - PLAYER_H
    vy = 0
    on_ground = True
    frame = 0
    scroll_x = 0.0
    move_speed = 4
    jump_power = -14
    gravity = 0.6

    poisoned = False
    poison_timer = 0
    POISON_DUR = 120

    items: list[FoodItem] = []
    particles: list[Particle] = []

    spawn_timer = 0
    SPAWN_RATE = 90

    state = "start"   # start / play / dead / win

    running = True
    while running:
        dt = clock.tick(FPS)

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE:
                    if state == "start":
                        state = "play"
                    elif state in ("dead","win"):
                        # Restart
                        return main()
                    elif state == "play" and on_ground:
                        vy = jump_power
                        on_ground = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if state == "start":
                    state = "play"
                elif state in ("dead","win"):
                    return main()
                elif state == "play" and on_ground:
                    vy = jump_power
                    on_ground = False

        # ── Update (hanya saat play) ───────────────────────────────────────
        if state == "play":
            frame += 1
            keys = pygame.key.get_pressed()

            # Gerak kiri/kanan
            if keys[pygame.K_LEFT]:
                px = max(scroll_x + 40, px - move_speed)
            if keys[pygame.K_RIGHT]:
                px += move_speed

            # Scroll kamera
            scroll_x = max(0, px - W * 0.35)

            # Gravitasi & lompat
            vy += gravity
            py += vy
            if py >= GROUND_Y - PLAYER_H:
                py = GROUND_Y - PLAYER_H
                vy = 0
                on_ground = True

            # Spawn makanan
            spawn_timer += 1
            if spawn_timer >= SPAWN_RATE:
                spawn_timer = 0
                fx = scroll_x + W + random.randint(50, 150)
                good = random.random() > 0.35   # 65% makanan baik
                spd = 2 + level * 0.5 + random.uniform(0, 1)
                items.append(FoodItem(fx, spd, good))

            # Update items
            for item in items:
                item.update()

            # Cek tabrakan player dengan makanan
            p_rect = pygame.Rect(px - scroll_x, py, PLAYER_W, PLAYER_H)
            for item in items:
                if not item.collected and p_rect.colliderect(item.rect(scroll_x)):
                    item.collected = True
                    ix = int(item.x - scroll_x)
                    iy = int(item.y)
                    if item.good:
                        score += 10 * level
                        nutrisi += 1
                        for _ in range(8):
                            particles.append(Particle(ix, iy, GREEN))
                        particles.append(Particle(ix, iy-20, GREEN, f"+{10*level}"))
                        particles.append(Particle(ix, iy-40, (100,255,100), f"✓ {item.data['name']}"))
                    else:
                        lives -= 1
                        poisoned = True
                        poison_timer = POISON_DUR
                        for _ in range(10):
                            particles.append(Particle(ix, iy, RED))
                        particles.append(Particle(ix, iy-20, RED, "KERACUNAN!"))
                        particles.append(Particle(ix, iy-44, PURPLE, f"✗ {item.data['name']}"))
                        if lives <= 0:
                            state = "dead"

            # Hapus item yang keluar layar atau sudah diambil
            items = [i for i in items if not i.collected and i.x > scroll_x - 100]

            # Racun timer
            if poisoned:
                poison_timer -= 1
                if poison_timer <= 0:
                    poisoned = False

            # Level up
            if nutrisi >= MAX_NUTRISI:
                nutrisi = 0
                level += 1
                MAX_NUTRISI = 10
                particles.append(Particle(W//2, H//2, YELLOW, f"LEVEL {level}!"))
                if level > 5:
                    state = "win"

            # Update partikel
            for p in particles:
                p.update()
            particles = [p for p in particles if p.life > 0]

        # ── Draw ──────────────────────────────────────────────────────────────
        draw_background(scroll_x)

        # Gambar items
        for item in items:
            item.draw(scroll_x)

        # Gambar player
        sx = int(px - scroll_x)
        draw_player(sx, int(py), frame, poisoned)

        # Partikel
        for p in particles:
            p.draw()

        # HUD
        draw_hud(score, level, lives, nutrisi, MAX_NUTRISI)

        # Efek keracunan (vignette merah)
        if poisoned:
            vgn = pygame.Surface((W, H), pygame.SRCALPHA)
            alpha = int(abs(math.sin(pygame.time.get_ticks()*0.01)) * 60 + 20)
            pygame.draw.rect(vgn, (200,0,0,alpha), (0,0,W,H))
            screen.blit(vgn, (0,0))
            warn = font_med.render("⚠ KERACUNAN! ⚠", True, RED)
            screen.blit(warn, (W//2 - warn.get_width()//2, H//2 - 16))

        # Overlay layar
        if state == "start":
            draw_overlay("MBG IPB UNIVERSITY", "SPACE / KLIK untuk mulai", YELLOW)
            hint = font_small.render("← → bergerak  |  SPACE/KLIK lompat  |  Jangan makan makanan berbahaya!", True, (200,255,200))
            screen.blit(hint, (W//2 - hint.get_width()//2, H//2 + 80))
        elif state == "dead":
            draw_overlay(f"GAME OVER  SKOR: {score}", "SPACE / KLIK untuk main lagi", RED)
        elif state == "win":
            draw_overlay(f"SELAMAT! SKOR: {score}", "SPACE / KLIK untuk main lagi", YELLOW)
            win2 = font_med.render("Kamu ahli gizi IPB sejati!", True, GREEN)
            screen.blit(win2, (W//2 - win2.get_width()//2, H//2 + 80))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()