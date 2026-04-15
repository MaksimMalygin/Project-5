import pygame
import random

pygame.init()
pygame.mixer.init()


WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.font.init()
font = pygame.font.SysFont("Arial", 20)

background = pygame.image.load("Background.jpg")
cannon_img = pygame.image.load("Cannon.png")
bullet_img = pygame.image.load("Bullet.png")
asteroid_img1 = pygame.image.load("Asteroid1.png")
asteroid_img2 = pygame.image.load("Asteroid2.png")

shoot_sound = pygame.mixer.Sound("laser.mp3")
explosion_sound = pygame.mixer.Sound("asteroid.mp3")
hit_sound = pygame.mixer.Sound("hp_hit.mp3")

shoot_sound.set_volume(0.3)
explosion_sound.set_volume(0.2)
hit_sound.set_volume(0.4)

pygame.mixer.music.load("sergequadrado-be-more-serious-loop-275528.mp3")
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)

cannon_width = cannon_img.get_width()
cannon_height = cannon_img.get_height()
cannon_speed = 7
cannon_x = 0
cannon_y = 0

bullets = pygame.sprite.Group()
bullet_speed = 10
bullet_delay = 10
bullet_current_time = 0
bullet_can_shoot = True

asteroids = pygame.sprite.Group()
asteroid_speed = 2
asteroid_delay = 55
asteroid_timer = 0

base_HP_start = 3
base_HP = base_HP_start
score = 0
game_ended = False

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = bullet_img
        self.rect = self.image.get_rect(midbottom=(x, y))

    def update(self):
        self.rect.y -= bullet_speed
        if self.rect.bottom < 0:
            self.kill()

class Asteroid(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = random.choice([asteroid_img1, asteroid_img2])
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.rect.width)
        self.rect.y = self.rect.height
        
    def update(self):
        self.rect.y += asteroid_speed
        if self.rect.bottom > HEIGHT:
            base_get_hit()
            self.kill()

def reset_game():
    global cannon_x, cannon_y, base_HP, score, game_ended
    cannon_x = WIDTH / 2
    cannon_y = HEIGHT - cannon_height
    bullets.empty()
    asteroids.empty()
    base_HP = base_HP_start
    score = 0
    game_ended = False

def controls():
    global cannon_x, cannon_y, bullet_can_shoot, bullet_current_time
    keys = pygame.key.get_pressed()
    if not game_ended:
        if keys[pygame.K_a] and cannon_x + cannon_width / 2 > 0:
            cannon_x -= cannon_speed
        if keys[pygame.K_d] and cannon_x + cannon_width / 2 < WIDTH:
            cannon_x += cannon_speed
        if keys[pygame.K_SPACE] and bullet_can_shoot:
            shoot_sound.play()
            bullets.add(Bullet(cannon_x + cannon_width / 2, cannon_y))
            bullet_can_shoot = False
        if not bullet_can_shoot:
            bullet_current_time +=1
            if bullet_current_time >= bullet_delay:
                bullet_current_time = 0
                bullet_can_shoot = True
    if keys[pygame.K_r]:
        reset_game()

def base_get_hit():
    global base_HP, game_ended
    hit_sound.play()
    base_HP -= 1
    if base_HP <= 0:
        game_ended = True

def asteroid_spawn():
    global asteroid_timer, asteroid_delay
    asteroid_timer += 1
    if asteroid_timer >= asteroid_delay:
        asteroid_timer = 0
        asteroids.add(Asteroid())

def draw():
    screen.blit(background, (0, 0))
    bullets.draw(screen)
    asteroids.draw(screen)
    screen.blit(cannon_img, (cannon_x, cannon_y))

    if game_ended:
        rect_width, rect_height = 450, 250
        rect_x = (WIDTH - rect_width) // 2
        rect_y = (HEIGHT - rect_height) // 2
        pygame.draw.rect(screen, (40, 40, 40), (rect_x, rect_y, rect_width, rect_height))
        pygame.draw.rect(screen, (255, 255, 255), (rect_x, rect_y, rect_width, rect_height), 1)
        game_over_text = font.render("Игра окончена!", True, (255, 50, 50))
        final_score_text = font.render(f"Финальный счёт: {score}", True, (255, 255, 255))
        restart_text = font.render("Нажмите R чтобы начать сначала", True, (200, 200, 200))
        screen.blit(game_over_text, game_over_text.get_rect(center=(WIDTH//2, rect_y + 60)))
        screen.blit(final_score_text, final_score_text.get_rect(center=(WIDTH//2, rect_y + 120)))
        screen.blit(restart_text, restart_text.get_rect(center=(WIDTH//2, rect_y + 180)))
    else:
        score_text = font.render(f"Очки: {score}", True, (255, 255, 255))
        screen.blit(score_text, (20, 20))

        hp_text = font.render(f"Жизни: {base_HP}", True, (255, 255, 255))
        screen.blit(hp_text, (WIDTH - 100, 20)) 

reset_game()
clock = pygame.time.Clock()
running = True


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    controls()
    if not game_ended:
        asteroid_spawn()
        bullets.update()
        asteroids.update()
        hits = pygame.sprite.groupcollide(asteroids, bullets, True, True)
        for hit in hits:
            explosion_sound.play()
            score += 10
    draw()

    pygame.display.flip()
    pygame.time.Clock().tick(60)
pygame.quit()
input("Нажмите Enter, чтобы выйти")