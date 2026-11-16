import math
import os
import random
import pygame

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption('PYGAME')
clock = pygame.time.Clock()
big_font = pygame.font.SysFont('arial', 64)
font = pygame.font.SysFont('arial', 34)
small_font = pygame.font.SysFont('arial', 22)

car = pygame.image.load('PYGAME/pictures/car_blue_1.png').convert_alpha()
road = pygame.image.load('PYGAME/pictures/round.png').convert()
road = pygame.transform.scale(road, (800, 600))

ROAD_LEFT = 150
ROAD_RIGHT = 650
show_borders = False

enemy_imgs = []
for name in ['car_red_1.png', 'car_yellow_1.png', 'car_green_1.png', 'car_black_1.png']:
    path = 'PYGAME/pictures/' + name
    if os.path.exists(path):
        enemy_imgs.append(pygame.transform.rotate(pygame.image.load(path).convert_alpha(), 180))

if not enemy_imgs:
    for color in [(255, 80, 80), (255, 220, 60), (80, 220, 100), (120, 120, 120)]:
        tinted = pygame.transform.rotate(car, 180).copy()
        tinted.fill(color + (255,), special_flags=pygame.BLEND_RGBA_MULT)
        enemy_imgs.append(tinted)

x = (ROAD_LEFT + ROAD_RIGHT - car.get_width()) // 2
y = 600 - car.get_height() - 60
speed = 5
FORWARD_speed = 10
back_speed = 5
road_speed = 6
road_y = 0

brake_factor = 1
traffic_factor = 1

enemies = []
spawn_timer = 0
lives = 3
MAX_LIVES = 3

crashed = False
crash_timer = 0
crash_pos = (0, 0)
particles = []

state = 'menu'
selected = 0
sound_on = True
volume = 0.5
pause_bg = None
diff_levels = [('Лёгко', (5, 8)), ('Средне', (7, 10)), ('Сложно', (10, 14))]
diff_index = 1

music_ok = False
crash_sound = None
try:
    if os.path.exists('PYGAME/sounds/iepmusic-speed-racing-music-615206.mp3'):
        pygame.mixer.music.load('PYGAME/sounds/iepmusic-speed-racing-music-615206.mp3')
        pygame.mixer.music.play(-1)
        music_ok = True
    if os.path.exists('PYGAME/sounds/pp.mp3'):
        crash_sound = pygame.mixer.Sound('PYGAME/sounds/pp.mp3')
except pygame.error:
    pass


def apply_sound():
    v = volume if sound_on else 0
    if music_ok:
        pygame.mixer.music.set_volume(v)
    if crash_sound:
        crash_sound.set_volume(v)


def set_volume(v):
    global volume
    volume = max(0.0, min(1.0, v))
    apply_sound()


apply_sound()


def draw_heart(surf, cx, cy, size, filled):
    pts = []
    for i in range(60):
        t = math.pi * 2 * i / 60
        px = 16 * math.sin(t) ** 3
        py = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + px * size / 34, cy - py * size / 34))
    if filled:
        pygame.draw.polygon(surf, (230, 30, 60), pts)
        pygame.draw.polygon(surf, (120, 0, 20), pts, 3)
        pygame.draw.circle(surf, (255, 170, 185), (int(cx - size * 0.22), int(cy - size * 0.2)), max(2, size // 10))
    else:
        pygame.draw.polygon(surf, (40, 40, 40), pts)
        pygame.draw.polygon(surf, (110, 110, 110), pts, 3)


def start_crash(cx, cy):
    global crashed, crash_timer, crash_pos, particles, lives
    crashed = True
    crash_timer = 0
    crash_pos = (cx, cy)
    lives -= 1
    particles = []
    if sound_on and crash_sound:
        crash_sound.play()
    for _ in range(60):
        particles.append({
            'x': cx,
            'y': cy,
            'vx': random.uniform(-7, 7),
            'vy': random.uniform(-7, 7),
            'life': random.randint(25, 60),
            'max': 60,
            'r': random.randint(4, 10),
        })


def reset(full):
    global x, y, enemies, spawn_timer, crashed, particles, lives, traffic_factor
    x = (ROAD_LEFT + ROAD_RIGHT - car.get_width()) // 2
    y = 600 - car.get_height() - 60
    enemies = []
    spawn_timer = 0
    crashed = False
    particles = []
    traffic_factor = 1.0
    if full:
        lives = MAX_LIVES


def get_buttons():
    if state == 'menu':
        return [
            ('Играть', 'play'),
            ('Настройки', 'settings'),
            ('Звук: ВКЛ' if sound_on else 'Звук: ВЫКЛ', 'sound'),
        ]
    if state == 'pause':
        return [
            ('Продолжить', 'resume'),
            ('Громкость: ' + str(int(volume * 100)) + '%', 'volume'),
            ('Звук: ВКЛ' if sound_on else 'Звук: ВЫКЛ', 'sound'),
            ('В меню', 'menu'),
        ]
    return [
        ('Сложность: ' + diff_levels[diff_index][0], 'difficulty'),
        ('Жизни: ' + str(MAX_LIVES), 'lives'),
        ('Границы: ВКЛ' if show_borders else 'Границы: ВЫКЛ', 'borders'),
        ('Назад', 'back'),
    ]


def button_rect(i):
    return pygame.Rect(240, 230 + i * 80, 320, 60)


def slider_bar(i):
    r = button_rect(i)
    return pygame.Rect(r.x + 25, r.bottom - 16, r.w - 50, 6)


def do_action(action):
    global state, selected, sound_on, diff_index, MAX_LIVES, show_borders
    if action == 'play':
        reset(full=True)
        state = 'game'
    elif action == 'settings':
        state = 'settings'
        selected = 0
    elif action == 'sound':
        sound_on = not sound_on
        apply_sound()
    elif action == 'difficulty':
        diff_index = (diff_index + 1) % len(diff_levels)
    elif action == 'lives':
        MAX_LIVES = MAX_LIVES % 5 + 1
    elif action == 'borders':
        show_borders = not show_borders
    elif action == 'resume':
        state = 'game'
    elif action == 'menu':
        state = 'menu'
        selected = 0
    elif action == 'back':
        state = 'menu'
        selected = 0


def draw_buttons():
    for i, (label, action) in enumerate(get_buttons()):
        rect = button_rect(i)
        active = (i == selected)
        pygame.draw.rect(screen, (230, 60, 60) if active else (60, 60, 70), rect, border_radius=14)
        pygame.draw.rect(screen, (255, 255, 255), rect, 3, border_radius=14)
        t = font.render(label, True, (255, 255, 255))
        if action == 'volume':
            screen.blit(t, (rect.centerx - t.get_width() // 2, rect.y + 4))
            bar = slider_bar(i)
            pygame.draw.rect(screen, (30, 30, 30), bar, border_radius=3)
            fill = pygame.Rect(bar.x, bar.y, int(bar.w * volume), bar.h)
            pygame.draw.rect(screen, (255, 255, 255), fill, border_radius=3)
            pygame.draw.circle(screen, (255, 255, 255), (bar.x + int(bar.w * volume), bar.centery), 8)
        else:
            screen.blit(t, (rect.centerx - t.get_width() // 2, rect.centery - t.get_height() // 2))


def draw_menu():
    screen.blit(road, (0, road_y))
    screen.blit(road, (0, road_y - 600))
    shade = pygame.Surface((800, 600), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 150))
    screen.blit(shade, (0, 0))
    title = 'ГОНКА' if state == 'menu' else 'НАСТРОЙКИ'
    text = big_font.render(title, True, (255, 255, 255))
    screen.blit(text, (400 - text.get_width() // 2, 100))
    draw_buttons()


def draw_pause():
    screen.blit(pause_bg, (0, 0))
    shade = pygame.Surface((800, 600), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 170))
    screen.blit(shade, (0, 0))
    text = big_font.render('ПАУЗА', True, (255, 255, 255))
    screen.blit(text, (400 - text.get_width() // 2, 100))
    draw_buttons()
    hint = small_font.render('A / D или мышь - громкость, Esc - продолжить', True, (200, 200, 200))
    screen.blit(hint, (400 - hint.get_width() // 2, 560))


running = True
while running:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    if state in ('menu', 'settings'):
        buttons = get_buttons()
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if state == 'menu':
                        running = False
                    else:
                        do_action('back')
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(buttons)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(buttons)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    do_action(buttons[selected][1])
            elif event.type == pygame.MOUSEMOTION:
                for i in range(len(buttons)):
                    if button_rect(i).collidepoint(event.pos):
                        selected = i
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(len(buttons)):
                    if button_rect(i).collidepoint(event.pos):
                        selected = i
                        do_action(buttons[i][1])
                        break
        selected = min(selected, len(get_buttons()) - 1)
        road_y = (road_y + 2) % 600
        draw_menu()
        pygame.display.update()
        clock.tick(60)
        continue

    if state == 'pause':
        buttons = get_buttons()
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    state = 'game'
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(buttons)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(buttons)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    set_volume(volume - 0.1)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    set_volume(volume + 0.1)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    do_action(buttons[selected][1])
            elif event.type == pygame.MOUSEMOTION:
                for i in range(len(buttons)):
                    if button_rect(i).collidepoint(event.pos):
                        selected = i
                        if buttons[i][1] == 'volume' and event.buttons[0]:
                            bar = slider_bar(i)
                            set_volume((event.pos[0] - bar.x) / bar.w)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(len(buttons)):
                    if button_rect(i).collidepoint(event.pos):
                        selected = i
                        if buttons[i][1] == 'volume':
                            bar = slider_bar(i)
                            set_volume((event.pos[0] - bar.x) / bar.w)
                        else:
                            do_action(buttons[i][1])
                        break
        if state == 'pause':
            draw_pause()
            pygame.display.update()
        clock.tick(60)
        continue

    for event in events:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pause_bg = screen.copy()
                state = 'pause'
                selected = 0
            if event.key == pygame.K_b:
                show_borders = not show_borders
    if state == 'pause':
        continue

    keys = pygame.key.get_pressed()

    if not crashed:
        braking = keys[pygame.K_DOWN] or keys[pygame.K_s]

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            x -= speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            x += speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            y -= FORWARD_speed
        if braking:
            y += back_speed

        x = max(ROAD_LEFT, min(x, ROAD_RIGHT - car.get_width()))
        y = max(0, min(y, 600 - car.get_height()))

        target = brake_factor if braking else 1.0
        traffic_factor += (target - traffic_factor) * 0.1

        road_y = (road_y + road_speed * traffic_factor) % 600

        spawn_timer += traffic_factor
        if spawn_timer >= random.randint(50, 90):
            spawn_timer = 0
            img = random.choice(enemy_imgs)
            ex = random.randint(ROAD_LEFT, ROAD_RIGHT - img.get_width())
            low, high = diff_levels[diff_index][1]
            enemies.append({
                'img': img,
                'x': ex,
                'y': -img.get_height(),
                'speed': random.randint(low, high),
            })

        player_rect = pygame.Rect(x, y, car.get_width(), car.get_height()).inflate(-12, -12)
        for e in enemies[:]:
            e['y'] += e['speed'] * traffic_factor
            e_rect = pygame.Rect(e['x'], e['y'], e['img'].get_width(), e['img'].get_height()).inflate(-12, -12)
            if e['y'] > 600:
                enemies.remove(e)
            elif e_rect.colliderect(player_rect):
                hit = e_rect.clip(player_rect)
                start_crash(hit.centerx, hit.centery)
                break
    else:
        crash_timer += 1
        for p in particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vx'] *= 0.95
            p['vy'] *= 0.95
            p['life'] -= 1
        particles = [p for p in particles if p['life'] > 0]
        if crash_timer > 120:
            reset(full=(lives <= 0))

    ox = oy = 0
    if crashed and crash_timer < 25:
        ox = random.randint(-8, 8)
        oy = random.randint(-8, 8)

    screen.blit(road, (ox, road_y + oy))
    screen.blit(road, (ox, road_y - 600 + oy))

    for e in enemies:
        if not (crashed and crash_timer > 8):
            screen.blit(e['img'], (e['x'] + ox, e['y'] + oy))

    if not (crashed and crash_timer > 8):
        screen.blit(car, (x + ox, y + oy))

    if crashed:
        if crash_timer < 15:
            radius = crash_timer * 7
            flash = pygame.Surface((800, 600), pygame.SRCALPHA)
            pygame.draw.circle(flash, (255, 255, 255, max(0, 255 - crash_timer * 16)), crash_pos, radius)
            screen.blit(flash, (0, 0))
        for p in particles:
            t = p['life'] / p['max']
            color = (255, int(60 + 180 * t), int(40 * t))
            pygame.draw.circle(screen, color, (int(p['x']), int(p['y'])), max(1, int(p['r'] * t)))
        if crash_timer > 25:
            msg = 'ИГРА ОКОНЧЕНА' if lives <= 0 else 'АВАРИЯ!'
            text = big_font.render(msg, True, (255, 60, 60))
            screen.blit(text, (400 - text.get_width() // 2, 260))

    if show_borders:
        pygame.draw.line(screen, (255, 0, 0), (ROAD_LEFT, 0), (ROAD_LEFT, 600), 2)
        pygame.draw.line(screen, (255, 0, 0), (ROAD_RIGHT, 0), (ROAD_RIGHT, 600), 2)

    for i in range(MAX_LIVES):
        draw_heart(screen, 35 + i * 45, 35, 30, i < lives)

    pygame.display.update()
    clock.tick(60)

pygame.quit()
