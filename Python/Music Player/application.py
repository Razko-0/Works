import os
import pygame


def get_image(image, images):
    image = pygame.image.load(f"{images}/{image}").convert()
    image.set_colorkey((255,255,255))
    return image

def display_text(screen, text, font, color, x, y):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))

def init_music(folder, musics, index, volume): # init
    file_path = os.path.join(folder, musics[index])
    pygame.mixer.music.load(file_path)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play(-1) # -1 = play in loop
    pygame.mixer.music.pause()

def change_music(folder, musics, index, volume, paused): # next / previous (codeindex change in main loop)
    pygame.mixer.music.unload()
    init_music(folder, musics, index, volume)
    if not paused:
        play(musics, index)


def pause(musics, index):
    pygame.mixer.music.pause()
    print(f"[PAUSED] {musics[index]}")


def play(musics, index):
    pygame.mixer.music.unpause()
    print(f"Now Playing: {musics[index]}")


class Sliders:
    def __init__(self, pos, size, init_val, minimum, maximum, images):
        self.left_pos = pos[0] - (size[0]//2)
        self.right_pos = pos[0] + (size[0]//2)
        self.top_pos = pos[1] - (size[1]//2)
        self.min = minimum
        self.max = maximum

        self.init_val = (self.right_pos - self.left_pos)*init_val # percentage


        self.container_image = pygame.image.load(f"{images}/container.png").convert()
        self.container_image.set_colorkey((255,255,255))
        self.container_rect = self.container_image.get_rect(topleft=(self.left_pos, self.top_pos))
        
        self.button_image = pygame.image.load(f"{images}/slider.png").convert()
        self.button_image.set_colorkey((255,255,255))
        self.button_rect = self.button_image.get_rect(topleft=(self.container_rect.centerx - 10, self.top_pos-5))

    def move_slider(self, mouse_pos):
        self.button_rect.centerx = mouse_pos[0]

    def render(self, screen):
        screen.blit(self.container_image, self.container_rect)
        screen.blit(self.button_image, self.button_rect)

    def get_val(self):
        val_range = self.right_pos - self.left_pos - 1 # -1 = the padding so we can get to 100%
        button_val = self.button_rect.centerx - self.left_pos
        return (button_val/val_range)*(self.max-self.min)+self.min # percentage * range + offset
    

def main():
# Init
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error as e:
        print("Audio initialization failed ! ", e)
        return
            
    pygame.display.set_caption("Music Player")
    screen = pygame.display.set_mode((1440, 720))

# Variables
    folder = "/home/razko/Musique/Musique/"
    images = "/home/razko/Documents/Programmation/python/Music Player/Textures/"
    mp3_files = [file for file in os.listdir(folder) if file.endswith(".mp3")] # all songs
    index = 1 # change later
    volume = 0.5 # initial volume
    angle = 0 # rotate
    paused = True
    disc_number = 0 # Change disc

    sliders = [
        Sliders((350, 620), (300, 50), volume, 0, 1, images) # Coords, Size, init_value, min, max
    ]

# Errors
    if not os.path.isdir(folder):
        print(f"folder '{folder}' not found.")

    if not mp3_files:
        print("No music files found.")

# Init music
    init_music(folder, mp3_files, index, volume)

# GUI
    # Music
    # play
    play_image = get_image("play.png", images)
    play_rect = play_image.get_rect(topleft=(360, 500))

    # pause
    pause_image = get_image("pause.png", images)
    pause_rect = pause_image.get_rect(topleft=(280, 500))

    # next
    next_image = get_image("next.png", images)
    next_rect = next_image.get_rect(topleft=(440, 500))

    # previous
    prev_image = get_image("previous.png", images)
    prev_rect = prev_image.get_rect(topleft=(200, 500))

    # CDs
    discs = []
    for i in range(4):
        discs.append(get_image(f"disc-{i}.png", images))
    discs.append(get_image("disc-999.png", images))

    current_disc_img = discs[disc_number]
    current_disc_rect = current_disc_img.get_rect(center=(350, 220))

    rot_disc_img = current_disc_img
    rot_disc_rect = current_disc_rect

    # Playlists
    song_0 = get_image("music_container.png", images)
    # Voir partie texte
    song_0_r = song_0.get_rect(topleft=(800, 150))

    # Background
    bg = get_image("background.png", images)
    bgr = bg.get_rect(topleft=(0, 0))


# Loop
    running = True
    while running:
        dt = pygame.time.Clock().tick(60) / 1000

        # mouse
        mouse_pos = pygame.mouse.get_pos()
        mouse_clicked = pygame.mouse.get_pressed()

        # init
        screen.blit(bg, bgr)

        # GUI
        screen.blit(play_image, play_rect)
        screen.blit(pause_image, pause_rect)
        screen.blit(next_image, next_rect)
        screen.blit(prev_image, prev_rect)

        screen.blit(song_0, song_0_r)
        if not paused:
            angle = (angle + 45 * dt) % 360  # 45 degrees per second
            rot_disc_img = pygame.transform.rotate(current_disc_img, angle)
            rot_disc_rect = rot_disc_img.get_rect(center=current_disc_rect.center)
        screen.blit(rot_disc_img, rot_disc_rect)


        for slider in sliders:
            if slider.container_rect.collidepoint(mouse_pos) and mouse_clicked[0]:
                slider.move_slider(mouse_pos)
                print(round(slider.get_val(), 2))
            pygame.mixer.music.set_volume(slider.get_val())
            slider.render(screen)

        # Texts
        # Music
        display_text(screen, "-", pygame.font.SysFont("Arial", 50), (255, 255, 255), 170, 585)
        display_text(screen, "+", pygame.font.SysFont("Arial", 50), (255, 255, 255), 510, 585)
        display_text(screen, f"Now playing: {mp3_files[index]}", pygame.font.SysFont("Arial", 30), (255, 255, 255), 170, 450)
        # Playlists
        display_text(screen, "Playlists", pygame.font.SysFont("Cambria", 60), (255, 255, 255), 1000, 40)

        song_x, song_y = song_0_r.x, song_0_r.y
        for i in range(len(mp3_files)):
            display_text(screen, mp3_files[i], pygame.font.SysFont("Arial", 50), (255, 255, 255), song_x, song_y)
            song_y += 65

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                print("Fermeture du jeu")

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Music
                if play_rect.collidepoint(event.pos):
                    play(mp3_files, index)
                    paused = False

                if pause_rect.collidepoint(event.pos):
                    pause(mp3_files, index)
                    paused = True

                if next_rect.collidepoint(event.pos):
                    if index == len(mp3_files) - 1:
                        index = 0
                    else:
                        index += 1
                    change_music(folder, mp3_files, index, pygame.mixer.music.get_volume(), paused)

                    # change disc
                    if disc_number == len(discs) - 1:
                        disc_number = 0
                    else:
                        disc_number += 1
                    current_disc_img = discs[disc_number]
                    rot_disc_img = current_disc_img
                    rot_disc_rect = current_disc_rect

                if prev_rect.collidepoint(event.pos):
                    if index == 0:
                        index = len(mp3_files) - 1
                    else:
                        index -= 1
                    change_music(folder, mp3_files, index, pygame.mixer.music.get_volume(), paused)

                    # change disc
                    if disc_number == 0:
                        disc_number = len(discs) - 1
                    else:
                        disc_number -= 1
                    current_disc_img = discs[disc_number]
                    rot_disc_img = current_disc_img
                    rot_disc_rect = current_disc_rect

                # Playlists
                if song_0_r.collidepoint(event.pos):
                    index = 0
                    change_music(folder, mp3_files, index, pygame.mixer.music.get_volume(), paused)
                    # change disc
                    if disc_number == len(discs) - 1:
                        disc_number = 0
                    else:
                        disc_number += 1
                    current_disc_img = discs[disc_number]
                    rot_disc_img = current_disc_img
                    rot_disc_rect = current_disc_rect


if __name__ == "__main__":
    main()
