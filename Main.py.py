
#!/usr/bin/env python3
"""
Kamarta Robotics Kids Learning App 

Run:
    pip install kivy kivymd pyttsx3 pillow
    python3 kids_learning_app.py
"""

import os
import random
import string
import threading
import math
from kivy.config import Config
Config.set('graphics', 'width', '480')
Config.set('graphics', 'height', '800')

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.core.audio import SoundLoader
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp

import pyttsx3

APP_TITLE = "🤖 Kamarta Robotics Kids Learning"
BASE_DIR = os.path.dirname(__file__)
IMAGES_DIR = os.path.join(BASE_DIR, "images")
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")
MUSIC_DIR = os.path.join(BASE_DIR, "music")

LETTERS = list(string.ascii_uppercase)
WORD_MAP = {
    "A": "Apple", "B": "Ball", "C": "Cat", "D": "Dog", "E": "Elephant",
    "F": "Fish", "G": "Grapes", "H": "Hat", "I": "Ice cream", "J": "Jug",
    "K": "Kite", "L": "Lion", "M": "Monkey", "N": "Nest", "O": "Orange",
    "P": "Parrot", "Q": "Queen", "R": "Rabbit", "S": "Sun", "T": "Tiger",
    "U": "Umbrella", "V": "Van", "W": "Watch", "X": "Xylophone", "Y": "Yak", "Z": "Zebra"
}

# TTS setup
tts = pyttsx3.init()
tts.setProperty('rate', 150)
tts.setProperty('volume', 1.0)
voices = tts.getProperty('voices')
if len(voices) > 1:
    tts.setProperty('voice', voices[1].id)

def speak_tts(text):
    def job():
        try:
            tts.say(text)
            tts.runAndWait()
        except Exception:
            pass
    threading.Thread(target=job, daemon=True).start()

class KamartaRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', spacing=8, padding=12, **kwargs)
        self.current_index = 0
        self.score = 0
        self.attempts = 0
        self.quiz_active = False
        self.bg_sound = None
        self.correct_sound = SoundLoader.load(os.path.join(SOUNDS_DIR, "correct.wav"))
        self.wrong_sound = SoundLoader.load(os.path.join(SOUNDS_DIR, "wrong.wav"))

        top_bar = BoxLayout(size_hint=(1, None), height=dp(48), spacing=8)
        brand = Label(text="🤖 Kamarta Robotics", font_size='20sp', size_hint=(0.6, 1))
        top_bar.add_widget(brand)
        self.mode_btn = Button(text="Theme: Bright", size_hint=(0.4, 1), on_press=self.toggle_theme)
        top_bar.add_widget(self.mode_btn)
        self.add_widget(top_bar)

        # card area
        self.card_area = AnchorLayout(size_hint=(1, 0.52))
        self.card = BoxLayout(orientation='vertical', size_hint=(0.92, 0.95), padding=10)
        self.img = Image(source=self.get_image_path(), allow_stretch=True, keep_ratio=True)
        self.card.add_widget(self.img)
        self.letter_label = Label(text=self.get_letter(), font_size='96sp', size_hint=(1, None), height=dp(80))
        self.card.add_widget(self.letter_label)
        self.word_label = Label(text=self.get_word_display(), font_size='26sp', size_hint=(1, None), height=dp(40))
        self.card.add_widget(self.word_label)
        self.card_area.add_widget(self.card)
        self.add_widget(self.card_area)

        # controls
        controls = BoxLayout(size_hint=(1, None), height=dp(80), spacing=8)
        self.prev_btn = Button(text="⬅ Prev", on_press=self.prev_letter)
        self.replay_btn = Button(text="🔊 Replay", on_press=self.replay_sound)
        self.next_btn = Button(text="Next ➡", on_press=self.next_letter)
        controls.add_widget(self.prev_btn)
        controls.add_widget(self.replay_btn)
        controls.add_widget(self.next_btn)
        self.add_widget(controls)

        qbox = BoxLayout(size_hint=(1, None), height=dp(44), spacing=8)
        self.quiz_btn = Button(text="🎯 Start Quiz", on_press=self.toggle_quiz)
        self.score_label = Label(text="Score: 0/0", size_hint=(0.4, 1))
        qbox.add_widget(self.quiz_btn)
        qbox.add_widget(self.score_label)
        self.add_widget(qbox)

        self.options_grid = GridLayout(cols=2, spacing=8, size_hint=(1, None), height=dp(240))
        self.option_buttons = []
        for i in range(4):
            b = Button(text="", font_size='28sp', on_press=self.on_option_selected)
            self.option_buttons.append(b)
            self.options_grid.add_widget(b)
        self.add_widget(self.options_grid)
        self.options_grid.height = 0
        self.options_grid.opacity = 0

        Clock.schedule_once(lambda dt: self.start_background_music(), 0.5)
        Clock.schedule_once(lambda dt: self.play_current_with_tts(), 1.0)

    def get_letter(self):
        return LETTERS[self.current_index]

    def get_image_path(self):
        p = os.path.join(IMAGES_DIR, f"{self.get_letter()}.png")
        return p if os.path.exists(p) else ""

    def get_word_display(self):
        l = self.get_letter()
        return f"{l} for {WORD_MAP.get(l, l)}"

    def animate_card(self):
        anim = Animation(opacity=0, duration=0.12) + Animation(opacity=1, duration=0.28)
        anim.start(self.card)

    def play_sound_file(self, path):
        if not path or not os.path.exists(path):
            return None
        s = SoundLoader.load(path)
        if s:
            s.play()
        return s

    def play_current_with_tts(self):
        letter = self.get_letter()
        word = WORD_MAP.get(letter, letter)
        p_mp3 = os.path.join(SOUNDS_DIR, f"{letter}.mp3")
        p_wav = os.path.join(SOUNDS_DIR, f"{letter}.wav")
        if os.path.exists(p_mp3):
            self.play_sound_file(p_mp3)
        elif os.path.exists(p_wav):
            self.play_sound_file(p_wav)
        else:
            speak_tts(f"{letter} for {word}")

    def start_background_music(self):
        p_mp3 = os.path.join(MUSIC_DIR, "bg.mp3")
        p_wav = os.path.join(MUSIC_DIR, "bg_loop.wav")
        bg_path = p_mp3 if os.path.exists(p_mp3) else p_wav
        if os.path.exists(bg_path):
            self.bg_sound = SoundLoader.load(bg_path)
            if self.bg_sound:
                try:
                    self.bg_sound.loop = True
                    self.bg_sound.play()
                except Exception:
                    def on_stop(instance):
                        instance.play()
                    self.bg_sound.bind(on_stop=on_stop)
                    self.bg_sound.play()

    def stop_background_music(self):
        if self.bg_sound:
            try:
                self.bg_sound.stop()
            except Exception:
                pass

    def next_letter(self, instance):
        if self.quiz_active:
            return
        if self.current_index < len(LETTERS) - 1:
            self.current_index += 1
            self.update_main_card()

    def prev_letter(self, instance):
        if self.quiz_active:
            return
        if self.current_index > 0:
            self.current_index -= 1
            self.update_main_card()

    def replay_sound(self, instance):
        self.play_current_with_tts()

    def update_main_card(self):
        self.img.source = self.get_image_path()
        self.letter_label.text = self.get_letter()
        self.word_label.text = self.get_word_display()
        self.animate_card()
        self.play_current_with_tts()

    def toggle_theme(self, instance):
        if self.mode_btn.text.endswith("Bright"):
            self.mode_btn.text = "Theme: Clean"
            self.letter_label.color = (0.1,0.1,0.1,1)
            self.word_label.color = (0.2,0.2,0.2,1)
        else:
            self.mode_btn.text = "Theme: Bright"
            self.letter_label.color = (0.05, 0.3, 0.95, 1)
            self.word_label.color = (0.3,0.3,0.3,1)

    def toggle_quiz(self, instance):
        if self.quiz_active:
            self.quiz_active = False
            self.quiz_btn.text = "🎯 Start Quiz"
            self.options_grid.height = 0
            self.options_grid.opacity = 0
            self.update_main_card()
        else:
            self.quiz_active = True
            self.quiz_btn.text = "✖ Stop Quiz"
            self.start_quiz_round()

    def start_quiz_round(self):
        self.correct_letter = random.choice(LETTERS)
        options = [self.correct_letter]
        while len(options) < 4:
            c = random.choice(LETTERS)
            if c not in options:
                options.append(c)
        random.shuffle(options)
        for i, btn in enumerate(self.option_buttons):
            btn.text = options[i]
            btn.background_color = (1,1,1,1)
            btn.disabled = False
        self.options_grid.height = dp(240)
        self.options_grid.opacity = 1
        self.letter_label.text = "❓"
        self.word_label.text = f"Find the letter: {self.correct_letter}"
        speak_tts(f"Find the letter {self.correct_letter}")
        if self.bg_sound:
            try:
                self.bg_sound.volume = 0.15
            except Exception:
                pass

    def on_option_selected(self, instance):
        if not self.quiz_active:
            return
        chosen = instance.text.strip()
        self.attempts += 1
        if chosen == self.correct_letter:
            self.score += 1
            if self.correct_sound:
                self.correct_sound.play()
            else:
                speak_tts("Correct")
            anim = Animation(background_color=(0,1,0,1), duration=0.15) + Animation(background_color=(1,1,1,1), duration=0.15)
            anim.start(instance)
            anim2 = Animation(opacity=0.0, duration=0.08) + Animation(opacity=1.0, duration=0.18)
            anim2.start(self.card)
        else:
            if self.wrong_sound:
                self.wrong_sound.play()
            else:
                speak_tts("Try again")
            anim = Animation(background_color=(1,0.3,0.3,1), duration=0.12) + Animation(background_color=(1,1,1,1), duration=0.2)
            anim.start(instance)
        self.update_score_label()
        instance.disabled = True
        Clock.schedule_once(lambda dt: self.after_option(), 0.8)

    def after_option(self):
        if self.bg_sound:
            try:
                self.bg_sound.volume = 1.0
            except Exception:
                pass
        if self.quiz_active:
            self.start_quiz_round()

    def update_score_label(self):
        self.score_label.text = f"Score: {self.score}/{self.attempts}"

class KamartaApp(App):
    def build(self):
        self.title = APP_TITLE
        return KamartaRoot()
    def on_stop(self):
        try:
            tts.stop()
        except Exception:
            pass

if __name__ == '__main__':
    KamartaApp().run()
