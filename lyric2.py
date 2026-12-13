import os
import re
import time
import pygame
import tkinter as tk
from tkinter import filedialog, messagebox


class LyricPlayer:

    def __init__(self, root):
        self.root = root
        self.root.title("Karaoke Lyric Player")
        self.root.geometry("900x600")
        self.root.configure(bg="#1e1e1e")

        pygame.mixer.init()

        self.LEAD_TIME = 1.0

        self.lyrics = []
        self.current_lyric_index = -1
        self.animation_job = None
        self.song_start_time = 0

        self.setup_ui()
        self.load_files()

    def setup_ui(self):

        self.title_label = tk.Label(
            self.root,
            text="No song loaded",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="#1e1e1e"
        )
        self.title_label.pack(pady=15)

        self.prev_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 18),
            fg="#666666",
            bg="#1e1e1e",
            wraplength=850,
            justify="center"
        )
        self.prev_label.pack(pady=20)

        self.lyric_label = tk.Label(
            self.root,
            text="Waiting for playback...",
            font=("Arial", 32, "bold"),
            fg="#00ff88",
            bg="#1e1e1e",
            wraplength=850,
            justify="center"
        )
        self.lyric_label.pack(expand=True)

        self.next_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 18),
            fg="#666666",
            bg="#1e1e1e",
            wraplength=850,
            justify="center"
        )
        self.next_label.pack(pady=20)

        controls = tk.Frame(self.root, bg="#1e1e1e")
        controls.pack(pady=20)

        self.play_btn = tk.Button(
            controls,
            text="Play",
            width=12,
            command=self.play,
            state="disabled"
        )
        self.play_btn.pack(side="left", padx=10)

        self.stop_btn = tk.Button(
            controls,
            text="Stop",
            width=12,
            command=self.stop,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=10)

    def load_files(self):

        audio_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[
                ("Audio Files", "*.mp3 *.wav *.ogg")
            ]
        )

        if not audio_path:
            return

        lrc_path = filedialog.askopenfilename(
            title="Select LRC File",
            filetypes=[
                ("LRC Files", "*.lrc")
            ]
        )

        if not lrc_path:
            messagebox.showerror(
                "Error",
                "Please select an LRC file."
            )
            return

        self.audio_path = audio_path

        self.parse_lrc(lrc_path)

        self.title_label.config(
            text=os.path.basename(audio_path)
        )

        self.play_btn.config(state="normal")

    def parse_lrc(self, lrc_path):

        self.lyrics.clear()

        pattern = re.compile(
            r"\[(\d{2}):(\d{2})\.(\d{2,3})\](.*)"
        )

        with open(
            lrc_path,
            "r",
            encoding="utf-8"
        ) as f:

            for line in f:

                match = pattern.match(
                    line.strip()
                )

                if not match:
                    continue

                minutes = int(match.group(1))
                seconds = int(match.group(2))
                millis = int(match.group(3).ljust(3, "0"))

                text = match.group(4).strip()

                total_time = (
                    minutes * 60
                    + seconds
                    + millis / 1000
                )

                self.lyrics.append(
                    (total_time, text)
                )

        self.lyrics.sort(
            key=lambda x: x[0]
        )

    def play(self):

        pygame.mixer.music.load(
            self.audio_path
        )

        pygame.mixer.music.play()

        self.song_start_time = time.perf_counter()

        self.current_lyric_index = -1

        self.play_btn.config(
            state="disabled"
        )

        self.stop_btn.config(
            state="normal"
        )

        self.update_lyrics()

    def stop(self):

        pygame.mixer.music.stop()

        if self.animation_job:
            try:
                self.root.after_cancel(
                    self.animation_job
                )
            except:
                pass

        self.play_btn.config(
            state="normal"
        )

        self.stop_btn.config(
            state="disabled"
        )

        self.prev_label.config(text="")
        self.next_label.config(text="")

        self.lyric_label.config(
            text="Playback stopped"
        )

        self.current_lyric_index = -1

    def animate_line(self, text, line_gap):

        if self.animation_job:
            try:
                self.root.after_cancel(
                    self.animation_job
                )
            except:
                pass

        self.lyric_label.config(text="")

        total_chars = max(1, len(text))

        animation_duration = min(
            0.8,
            max(
                0.3,
                line_gap * 0.35
            )
        )

        interval = int(
            animation_duration * 1000 / total_chars
        )

        interval = max(15, interval)

        def reveal(index=0):

            self.lyric_label.config(
                text=text[:index]
            )

            if index <= len(text):

                self.animation_job = self.root.after(
                    interval,
                    lambda: reveal(index + 1)
                )

        reveal()

    def update_lyrics(self):

        if not pygame.mixer.music.get_busy():

            self.stop()
            return

        current_time = (
            time.perf_counter()
            - self.song_start_time
        )

        new_index = -1

        for i, (t, txt) in enumerate(
            self.lyrics
        ):

            if current_time >= (
                t - self.LEAD_TIME
            ):
                new_index = i
            else:
                break

        if (
            new_index != -1
            and new_index != self.current_lyric_index
        ):

            self.current_lyric_index = new_index

            current_text = self.lyrics[
                new_index
            ][1]

            if new_index > 0:

                self.prev_label.config(
                    text=self.lyrics[
                        new_index - 1
                    ][1]
                )

            else:
                self.prev_label.config(
                    text=""
                )

            if new_index < len(self.lyrics) - 1:

                self.next_label.config(
                    text=self.lyrics[
                        new_index + 1
                    ][1]
                )

            else:
                self.next_label.config(
                    text=""
                )

            if new_index < len(self.lyrics) - 1:

                line_gap = (
                    self.lyrics[
                        new_index + 1
                    ][0]
                    -
                    self.lyrics[
                        new_index
                    ][0]
                )

            else:

                line_gap = 2.0

            self.animate_line(
                current_text,
                line_gap
            )

        self.root.after(
            16,
            self.update_lyrics
        )


if __name__ == "__main__":

    root = tk.Tk()

    app = LyricPlayer(root)

    root.mainloop()