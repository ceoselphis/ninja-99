import pygame
import sys
import math
import random
import os

# --- CONFIGURACIÓN Y CONSTANTES ---
ANCHO_PANTALLA, ALTO_PANTALLA = 800, 600
ANCHO_MUNDO, ALTO_MUNDO = 2400, 1800
FPS = 60

# Colores
GRIS_OSCURO = (30, 30, 30)
AZUL = (0, 120, 255)
ROJO = (255, 50, 50)
NARANJA = (255, 165, 0)
PURPURA = (128, 0, 128)
DORADO = (255, 215, 0)
BLANCO = (255, 255, 255)
VERDE = (0, 255, 100)
CIAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
NEON = (57, 255, 20)

LUGARES_CARACAS = [
    "Altamira", "Sabana Grande", "El Ávila", "Petare", "Las Mercedes", 
    "El Silencio", "La Candelaria", "Chacao", "Los Palos Grandes", "Cota Mil",
    "La Carlota", "Parque del Este", "Plaza Venezuela", "El Hatillo", "Baruta",
    "Caricuao", "Catia", "San Bernardino", "El Paraíso", "Centro Simón Bolívar"
]

LUGARES_MUNDO = [
    "París, Francia", "Tokio, Japón", "Nueva York, USA", "Londres, UK", "Cairo, Egipto",
    "Roma, Italia", "Beijing, China", "Moscú, Rusia", "Río de Janeiro, Brasil", "Sídney, Australia"
]

HISTORIA_NIVELES = [
    "El escape comienza. Los Chasers te buscan.",
    "Bulevar comercial. No hay donde esconderse.",
    "La montaña sagrada. Sube y sobrevive.",
    "Laberinto urbano. Cuidado con los emboscadas.",
    "Zona de élite. Los enemigos están bien armados.",
    "Centro histórico. El silencio precede la tormenta.",
    "Calles coloniales. Alístate para la pelea.",
    "Distrito financiero. Usa las sombras de los rascacielos.",
    "Zona residencial. Los árboles no te ocultarán.",
    "Autopista mortal. Cuidado con los Speeders.",
    "Base aérea. Te están esperando en la pista.",
    "El parque. Relajante, pero mortal.",
    "Plaza principal. La fuente está manchada.",
    "Pueblo antiguo. Cada esquina es un peligro.",
    "Colinas peligrosas. Mantén la altura.",
    "Bloques de concreto. Una trampa de la ciudad.",
    "El mercado negro. Mercenarios por todas partes.",
    "Zona médica. Cura tus heridas si puedes.",
    "El paraíso perdido. No te confíes.",
    "El Centro del Poder. ¡El Jefe de Caracas te espera!",
    "París, la ciudad de la luz. Los robots patrullan.",
    "Tokio, ciudad neón. Tecnología alienígena detectada.",
    "Nueva York, la gran manzana. La invasión comenzó.",
    "Londres. La niebla oculta a los Chasers mutantes.",
    "Cairo, bajo las pirámides. Antiguos horrores despiertan.",
    "Roma, el Coliseo. Eres el nuevo gladiador.",
    "Beijing, la Gran Muralla. Una defensa impenetrable.",
    "Moscú, la Plaza Roja. El frío congela tus venas.",
    "Río, bajo el Cristo. La batalla final se acerca.",
    "Sídney, la Ópera. ¡El Jefe Mundial definitivo!"
]

class Camera:
    def __init__(self, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    def apply(self, entity):
        if isinstance(entity, pygame.Rect): return entity.move(self.camera.topleft)
        return entity.rect.move(self.camera.topleft)

    def update(self, target):
        x = -target.rect.centerx + int(ANCHO_PANTALLA / 2)
        y = -target.rect.centery + int(ALTO_PANTALLA / 2)
        x = min(0, max(-(self.width - ANCHO_PANTALLA), x))
        y = min(0, max(-(self.height - ALTO_PANTALLA), y))
        self.camera = pygame.Rect(x, y, self.width, self.height)

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill((40, 40, 50))
        pygame.draw.rect(self.image, (60, 60, 80), (0, 0, w, h), 4)
        self.rect = self.image.get_rect(topleft=(x, y))

class Medkit(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.rect(self.image, BLANCO, (0, 0, 30, 30), border_radius=5)
        pygame.draw.rect(self.image, ROJO, (12, 5, 6, 20))
        pygame.draw.rect(self.image, ROJO, (5, 12, 20, 6))
        self.rect = self.image.get_rect(center=(x, y))

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, speed, color=ROJO):
        super().__init__()
        self.image = pygame.Surface((15, 15), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (7, 7), 7)
        self.rect = self.image.get_rect(center=(x, y))
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if not pygame.Rect(0, 0, ANCHO_MUNDO, ALTO_MUNDO).colliderect(self.rect):
            self.kill()

class Player:
    def __init__(self, image):
        self.image = pygame.transform.scale(image, (40, 40))
        self.rect = self.image.get_rect(center=(200, 200))
        self.speed = 8
        self.health = 100
        self.max_health = 100
        self.dash_cooldown = 0
        self.is_dashing = False
        self.dash_timer = 0
        self.attack_cooldown = 0
        self.is_attacking = False
        self.attack_timer = 0
        self.attack_rect = pygame.Rect(0, 0, 100, 100)

    def update(self, keys, obstacles):
        if (keys[pygame.K_LSHIFT] or keys[pygame.K_SPACE]) and self.dash_cooldown == 0:
            self.is_dashing = True; self.dash_timer = 12; self.dash_cooldown = 70

        vel = self.speed * 2.5 if self.is_dashing else self.speed
        h_move = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: h_move -= vel
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: h_move += vel
        self.rect.x += h_move
        for obs in obstacles:
            if self.rect.colliderect(obs.rect):
                if h_move > 0: self.rect.right = obs.rect.left
                else: self.rect.left = obs.rect.right

        v_move = 0
        if keys[pygame.K_UP] or keys[pygame.K_w]: v_move -= vel
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: v_move += vel
        self.rect.y += v_move
        for obs in obstacles:
            if self.rect.colliderect(obs.rect):
                if v_move > 0: self.rect.bottom = obs.rect.top
                else: self.rect.top = obs.rect.bottom

        self.rect.clamp_ip(pygame.Rect(0, 0, ANCHO_MUNDO, ALTO_MUNDO))
        if self.dash_timer > 0: self.dash_timer -= 1
        else: self.is_dashing = False
        if self.dash_cooldown > 0: self.dash_cooldown -= 1
        if self.attack_timer > 0: self.attack_timer -= 1
        else: self.is_attacking = False
        if self.attack_cooldown > 0: self.attack_cooldown -= 1

    def attack(self):
        if self.attack_cooldown <= 0:
            self.is_attacking = True; self.attack_timer = 14; self.attack_cooldown = 18
            self.attack_rect.center = self.rect.center
            return True
        return False

    def draw(self, screen, camera):
        screen.blit(self.image, camera.apply(self))
        if self.is_attacking:
            pos = camera.apply(self.attack_rect)
            pygame.draw.circle(screen, CIAN, pos.center, 50, 6)

class Monster:
    def __init__(self, image, type_name="CHASER"):
        self.type = type_name
        self.rect = pygame.Rect(0, 0, 45, 45)
        self.rect.center = (random.randint(1000, ANCHO_MUNDO), random.randint(0, ALTO_MUNDO))
        self.teleport_cooldown = 0
        
        if type_name == "SPEEDER":
            self.speed = 7.0; self.damage = 1.8; self.color = NARANJA; self.health = 80
            self.image = pygame.transform.scale(image, (35, 35)); self.rect.size = (35, 35)
        elif type_name == "TANK":
            self.speed = 2.8; self.damage = 10; self.color = PURPURA; self.health = 600
            self.image = pygame.transform.scale(image, (85, 85)); self.rect.size = (85, 85)
        elif type_name == "ROBOT":
            self.speed = 4.5; self.damage = 5; self.color = (200, 200, 200); self.health = 350
            self.image = pygame.transform.scale(image, (55, 55)); self.rect.size = (55, 55)
        elif type_name == "ALIEN":
            self.speed = 5.0; self.damage = 4; self.color = (0, 255, 0); self.health = 200
            self.image = pygame.transform.scale(image, (45, 45)); self.teleport_cooldown = 100
        else: # CHASER
            self.speed = 4.5; self.damage = 4; self.color = None; self.health = 180
            self.image = pygame.transform.scale(image, (45, 45))
        self.max_health = self.health

    def update(self, target_rect):
        dx = target_rect.centerx - self.rect.centerx
        dy = target_rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        
        if self.type == "ALIEN":
            if self.teleport_cooldown <= 0 and dist < 400:
                self.rect.centerx += dx * 0.4
                self.rect.centery += dy * 0.4
                self.teleport_cooldown = 150
            else: self.teleport_cooldown -= 1

        if dist != 0:
            self.rect.x += (dx / dist) * self.speed
            self.rect.y += (dy / dist) * self.speed

    def draw(self, screen, camera):
        pos = camera.apply(self)
        screen.blit(self.image, pos)
        if self.color:
            ov = self.image.copy(); ov.fill(self.color, special_flags=pygame.BLEND_RGB_MULT)
            screen.blit(ov, pos)
        if self.health < self.max_health:
            pygame.draw.rect(screen, (0,0,0), (pos.x, pos.y - 10, pos.width, 5))
            pygame.draw.rect(screen, VERDE, (pos.x, pos.y - 10, pos.width * (self.health/self.max_health), 5))

class Boss:
    def __init__(self, image, type_name="CARACAS"):
        self.type = type_name
        size = 350 if type_name == "CARACAS" else 500
        self.image = pygame.transform.scale(image, (size, size))
        self.rect = self.image.get_rect(center=(ANCHO_MUNDO - 500, ALTO_MUNDO // 2))
        self.health = 10000 if type_name == "CARACAS" else 20000
        self.max_health = self.health
        self.speed = 4.8; self.shoot_cooldown = 0

    def update(self, target_rect, bullets_group):
        dx = target_rect.centerx - self.rect.centerx
        dy = target_rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.rect.x += (dx / dist) * self.speed
            self.rect.y += (dy / dist) * self.speed
        if self.shoot_cooldown <= 0:
            angle = math.atan2(dy, dx)
            bullets = 8 if self.type == "CARACAS" else 15
            color = PURPURA if self.type == "CARACAS" else MAGENTA
            for i in range(-(bullets//2), (bullets//2)+1): 
                bullets_group.add(Bullet(self.rect.centerx, self.rect.centery, angle + i*0.18, 11, color))
            self.shoot_cooldown = 35
        else: self.shoot_cooldown -= 1

    def draw(self, screen, camera):
        pos = camera.apply(self)
        screen.blit(self.image, pos)
        if self.type == "WORLD":
            ov = self.image.copy(); ov.fill(MAGENTA, special_flags=pygame.BLEND_RGB_MULT)
            screen.blit(ov, pos)
        pygame.draw.rect(screen, (0,0,0), (pos.x, pos.y - 60, pos.width, 35))
        pygame.draw.rect(screen, ROJO, (pos.x, pos.y - 60, pos.width * (self.health / self.max_health), 35))

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
        pygame.display.set_caption("Ninja Escape: World Chronicles")
        self.clock = pygame.time.Clock(); self.load_assets()
        self.font = pygame.font.SysFont("Consolas", 30, bold=True)
        self.small_font = pygame.font.SysFont("Consolas", 18, bold=True)
        self.level = 1; self.state = "MENU"; self.create_level_selection_buttons(); self.reset_level()

    def load_assets(self):
        try:
            self.ninja_img = pygame.image.load("assets/ninja.png").convert_alpha()
            self.monster_img = pygame.image.load("assets/monster.png").convert_alpha()
            self.bg_venezuela = []
            for i in range(1, 21):
                try:
                    bg = pygame.image.load(f"assets/bg{i}.png").convert()
                    self.bg_venezuela.append(pygame.transform.scale(bg, (ANCHO_PANTALLA, ALTO_PANTALLA)))
                except: pass
            self.bg_world = []
            for i in range(1, 11):
                try:
                    bg = pygame.image.load(f"assets/world{i}.png").convert()
                    self.bg_world.append(pygame.transform.scale(bg, (ANCHO_PANTALLA, ALTO_PANTALLA)))
                except: pass
            
            try:
                self.cover_img = pygame.image.load("assets/cover.png").convert()
                self.cover_img = pygame.transform.scale(self.cover_img, (ANCHO_PANTALLA, ALTO_PANTALLA))
            except:
                self.cover_img = None
            
            try:
                pygame.mixer.music.load("assets/music.wav")
                pygame.mixer.music.set_volume(0.4)
                pygame.mixer.music.play(-1)
            except: pass
        except:
            self.ninja_img = pygame.Surface((40, 40)); self.ninja_img.fill(AZUL)
            self.monster_img = pygame.Surface((45, 45)); self.monster_img.fill(ROJO)
            self.bg_venezuela = [pygame.Surface((ANCHO_PANTALLA, ALTO_PANTALLA))]
            self.bg_world = []
            self.cover_img = None

    def create_level_selection_buttons(self):
        self.level_buttons = []
        rows, cols = 5, 6
        btn_w, btn_h = 60, 60; gap = 15
        start_x = (ANCHO_PANTALLA - (cols * btn_w + (cols - 1) * gap)) // 2; start_y = 120
        for i in range(30):
            r, c = i // cols, i % cols
            rect = pygame.Rect(start_x + c * (btn_w + gap), start_y + r * (btn_h + gap), btn_w, btn_h)
            self.level_buttons.append({"rect": rect, "level": i + 1})

    def reset_level(self):
        self.camera = Camera(ANCHO_MUNDO, ALTO_MUNDO)
        self.player = Player(self.ninja_img)
        self.obstacles = pygame.sprite.Group(); self.medkits = pygame.sprite.Group(); self.bullets = pygame.sprite.Group(); self.monsters = []
        self.boss = None
        
        if self.level <= 20:
            self.lugar_actual = LUGARES_CARACAS[self.level - 1]
            if len(self.bg_venezuela) >= self.level:
                self.current_bg = self.bg_venezuela[self.level - 1]
            elif len(self.bg_venezuela) > 0:
                self.current_bg = self.bg_venezuela[(self.level - 1) % len(self.bg_venezuela)]
            else:
                self.current_bg = pygame.Surface((ANCHO_PANTALLA, ALTO_PANTALLA))
            self.level_tint = None
            if 6 <= self.level <= 10: self.level_tint = (255, 200, 150)
            elif 11 <= self.level <= 15: self.level_tint = (120, 120, 255)
            elif 16 <= self.level <= 20: self.level_tint = (180, 120, 255)
            self.goal_type = "PUERTA" if self.level <= 5 else "ESCALERA" if self.level <= 10 else "PORTAL" if self.level <= 15 else "HELICÓPTERO"
        else:
            self.lugar_actual = LUGARES_MUNDO[self.level - 21]
            if len(self.bg_world) >= (self.level - 20):
                self.current_bg = self.bg_world[self.level - 21]
            else:
                self.current_bg = self.bg_venezuela[0]
            self.level_tint = None # No tint for world since backgrounds are already unique
            self.goal_type = "NAVECITA" if self.level < 30 else "LIBERTAD"

        self.flip_h = random.choice([True, False])
        gx, gy = random.randint(1000, ANCHO_MUNDO-200), random.randint(100, ALTO_MUNDO-200)
        self.goal = pygame.Rect(gx, gy, 120, 160)

        if self.level == 20: self.boss = Boss(self.monster_img, "CARACAS")
        elif self.level == 30: self.boss = Boss(self.monster_img, "WORLD")
        else:
            for _ in range(50): self.obstacles.add(Obstacle(random.randint(400, ANCHO_MUNDO-300), random.randint(100, ALTO_MUNDO-100), random.randint(80, 250), random.randint(80, 250)))
            for _ in range(15): self.medkits.add(Medkit(random.randint(100, ANCHO_MUNDO-100), random.randint(100, ALTO_MUNDO-100)))
            num_m = 9 + (self.level // 2)
            if self.level <= 20: types = ["CHASER", "SPEEDER", "TANK"]
            else: types = ["ROBOT", "ALIEN", "TANK", "SPEEDER"]
            for _ in range(num_m): self.monsters.append(Monster(self.monster_img, random.choice(types)))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == "PLAYING" and event.button == 1: self.player.attack()
                if self.state == "MENU":
                    if pygame.Rect(ANCHO_PANTALLA//2 - 150, 250, 300, 60).collidepoint(event.pos): self.state = "LEVEL_INTRO"; self.level = 1; self.reset_level()
                    elif pygame.Rect(ANCHO_PANTALLA//2 - 150, 350, 300, 60).collidepoint(event.pos): self.state = "LEVEL_SELECT"
                elif self.state == "LEVEL_SELECT":
                    for b in self.level_buttons:
                        if b["rect"].collidepoint(event.pos): self.level = b["level"]; self.state = "LEVEL_INTRO"; self.reset_level()
                    if pygame.Rect(30, 520, 120, 50).collidepoint(event.pos): self.state = "MENU"
                elif self.state == "LEVEL_INTRO":
                    self.state = "PLAYING"
            if event.type == pygame.KEYDOWN:
                if self.state == "PLAYING" and (event.key in [pygame.K_j, pygame.K_k, pygame.K_x, pygame.K_z, pygame.K_c]): self.player.attack()
                if self.state == "MENU" and event.key == pygame.K_SPACE: self.state = "LEVEL_INTRO"; self.level = 1; self.reset_level()
                if self.state == "VICTORY" and event.key == pygame.K_SPACE: self.state = "MENU"
                if self.state == "LEVEL_INTRO" and event.key == pygame.K_SPACE: self.state = "PLAYING"

    def update(self):
        if self.state == "PLAYING":
            self.player.update(pygame.key.get_pressed(), self.obstacles); self.camera.update(self.player); self.bullets.update()
            if self.player.is_attacking:
                for m in self.monsters[:]:
                    if self.player.attack_rect.colliderect(m.rect):
                        m.health -= 60; 
                        if m.health <= 0: self.monsters.remove(m)
                if self.boss and self.player.attack_rect.colliderect(self.boss.rect): self.boss.health -= 80
            for b in self.bullets:
                if self.player.rect.colliderect(b.rect):
                    self.player.health -= 10; b.kill(); 
                    if self.player.health <= 0: self.state = "MENU"
            for m in self.monsters:
                m.update(self.player.rect)
                if self.player.rect.colliderect(m.rect):
                    self.player.health -= m.damage
                    if self.player.health <= 0: self.state = "MENU"
            for h in pygame.sprite.spritecollide(self.player, self.medkits, True): self.player.health = min(100, self.player.health + 60)
            if self.boss:
                self.boss.update(self.player.rect, self.bullets)
                if self.player.rect.colliderect(self.boss.rect): self.player.health -= 12
                if self.boss.health <= 0:
                    if self.level == 20: self.level += 1; self.reset_level(); self.state = "LEVEL_INTRO"
                    else: self.state = "VICTORY"
                if self.player.health <= 0: self.state = "MENU"
            if self.player.rect.colliderect(self.goal):
                if self.level < 30: self.level += 1; self.reset_level(); self.state = "LEVEL_INTRO"
                else: self.state = "VICTORY"

    def draw(self):
        self.screen.fill((0, 0, 0))
        if self.state == "PLAYING":
            base_bg = pygame.transform.flip(self.current_bg, self.flip_h, False)
            for x in range(0, ANCHO_MUNDO, ANCHO_PANTALLA):
                for y in range(0, ALTO_MUNDO, ALTO_PANTALLA):
                    self.screen.blit(base_bg, (x + self.camera.camera.x, y + self.camera.camera.y))
            if self.level_tint:
                ov = pygame.Surface((ANCHO_PANTALLA, ALTO_PANTALLA)); ov.set_alpha(80); ov.fill(self.level_tint); self.screen.blit(ov, (0, 0))
            for obs in self.obstacles: self.screen.blit(obs.image, self.camera.apply(obs))
            for med in self.medkits: self.screen.blit(med.image, self.camera.apply(med))
            for b in self.bullets: self.screen.blit(b.image, self.camera.apply(b))
            pygame.draw.rect(self.screen, DORADO, self.camera.apply(self.goal), border_radius=20)
            gt = self.small_font.render(self.goal_type, True, BLANCO); self.screen.blit(gt, (self.camera.apply(self.goal).centerx - gt.get_width()//2, self.camera.apply(self.goal).centery - gt.get_height()//2))
            self.player.draw(self.screen, self.camera)
            for m in self.monsters: m.draw(self.screen, self.camera)
            if self.boss: self.boss.draw(self.screen, self.camera)
            # HUD
            pygame.draw.rect(self.screen, (20,20,20), (20, 70, 200, 25), border_radius=5)
            pygame.draw.rect(self.screen, VERDE, (20, 70, 200 * (self.player.health/100), 25), border_radius=5)
            color_txt = NEON if self.level <= 20 else MAGENTA
            self.screen.blit(self.font.render(f"MUNDO: {self.lugar_actual}", True, color_txt), (20, 20))
            self.screen.blit(self.small_font.render(f"PISO: {self.level}/30 | VIDA: {int(self.player.health)}%", True, BLANCO), (20, 100))
        elif self.state == "MENU":
            if getattr(self, 'cover_img', None):
                self.screen.blit(self.cover_img, (0, 0))
                # Add dark overlay for text readability
                ov = pygame.Surface((ANCHO_PANTALLA, ALTO_PANTALLA)); ov.set_alpha(120); ov.fill((0,0,0)); self.screen.blit(ov, (0,0))
            
            t = self.font.render("NINJA ESCAPE: WORLD CHRONICLES", True, NEON); self.screen.blit(t, (ANCHO_PANTALLA//2 - t.get_width()//2, 100))
            b1 = pygame.Rect(ANCHO_PANTALLA//2 - 150, 250, 300, 60); pygame.draw.rect(self.screen, (0, 100, 200), b1, border_radius=10); t1 = self.font.render("INICIAR", True, BLANCO); self.screen.blit(t1, (b1.centerx - t1.get_width()//2, b1.centery - t1.get_height()//2))
            b2 = pygame.Rect(ANCHO_PANTALLA//2 - 150, 350, 300, 60); pygame.draw.rect(self.screen, (50, 50, 70), b2, border_radius=10); t2 = self.font.render("NIVELES", True, BLANCO); self.screen.blit(t2, (b2.centerx - t2.get_width()//2, b2.centery - t2.get_height()//2))
        elif self.state == "LEVEL_SELECT":
            t = self.font.render("SELECCIONA NIVEL (1-30)", True, NEON); self.screen.blit(t, (ANCHO_PANTALLA//2 - t.get_width()//2, 50))
            for b in self.level_buttons:
                c = (0, 150, 255) if b["rect"].collidepoint(pygame.mouse.get_pos()) else (0, 80, 150); pygame.draw.rect(self.screen, c, b["rect"], border_radius=8)
                lt = self.small_font.render(str(b["level"]), True, BLANCO); self.screen.blit(lt, (b["rect"].centerx - lt.get_width()//2, b["rect"].centery - lt.get_height()//2))
            bk = pygame.Rect(30, 520, 120, 50); pygame.draw.rect(self.screen, (150, 50, 50), bk, border_radius=10); bt = self.small_font.render("VOLVER", True, BLANCO); self.screen.blit(bt, (bk.centerx - bt.get_width()//2, bk.centery - bt.get_height()//2))
        elif self.state == "LEVEL_INTRO":
            if getattr(self, 'current_bg', None):
                self.screen.blit(pygame.transform.scale(self.current_bg, (ANCHO_PANTALLA, ALTO_PANTALLA)), (0,0))
                ov = pygame.Surface((ANCHO_PANTALLA, ALTO_PANTALLA)); ov.set_alpha(180); ov.fill((0,0,0)); self.screen.blit(ov, (0,0))
            
            t1 = self.font.render(f"NIVEL {self.level}: {self.lugar_actual}", True, NEON); self.screen.blit(t1, (ANCHO_PANTALLA//2 - t1.get_width()//2, 200))
            historia = HISTORIA_NIVELES[self.level - 1]
            t2 = self.small_font.render(historia, True, BLANCO); self.screen.blit(t2, (ANCHO_PANTALLA//2 - t2.get_width()//2, 280))
            
            t3 = self.small_font.render("PRESIONA ESPACIO O CLICK PARA COMENZAR", True, DORADO); self.screen.blit(t3, (ANCHO_PANTALLA//2 - t3.get_width()//2, 400))
        elif self.state == "VICTORY":
            win = self.font.render("¡CONQUISTASTE EL MUNDO!", True, DORADO); self.screen.blit(win, (ANCHO_PANTALLA//2 - win.get_width()//2, 300))
        pygame.display.flip()
    def run(self):
        while True: self.handle_events(); self.update(); self.draw(); self.clock.tick(FPS)
if __name__ == "__main__": Game().run()
