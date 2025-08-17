# core/sound.py
import os
import pygame

# Essaie plusieurs drivers audio (évite "mixer not initialized")
_POSSIBLE_DRIVERS = ("wasapi", "directsound", "winmm", "coreaudio", "pulseaudio", "alsa", "dsp", "dummy")

def init_audio():
    """Initialise le mixer de façon robuste."""
    # Important: pre_init AVANT pygame.init()
    if not pygame.mixer.get_init():
        # Si aucun driver imposé, tente en cascade
        if "SDL_AUDIODRIVER" not in os.environ:
            for drv in _POSSIBLE_DRIVERS:
                try:
                    os.environ["SDL_AUDIODRIVER"] = drv
                    pygame.mixer.pre_init(44100, -16, 2, 512)
                    pygame.init()
                    pygame.mixer.init()
                    break
                except Exception:
                    try:
                        pygame.mixer.quit()
                    except Exception:
                        pass
            else:
                # Dernier recours : initialisation standard
                pygame.mixer.pre_init(44100, -16, 2, 512)
                pygame.init()
                pygame.mixer.init()
        else:
            pygame.mixer.pre_init(44100, -16, 2, 512)
            pygame.init()
            pygame.mixer.init()

        pygame.mixer.set_num_channels(32)

class SoundManager:
    _hit = None

    @classmethod
    def load(cls):
        """Charge les sons une seule fois."""
        if not pygame.mixer.get_init():
            return
        path = os.path.join("assets", "sounds", "hit.wav")
        if os.path.exists(path):
            cls._hit = pygame.mixer.Sound(path)
            cls._hit.set_volume(0.6)  # ajuste le volume si besoin

    @classmethod
    def play_hit(cls):
        if pygame.mixer.get_init() and cls._hit:
            cls._hit.play()
