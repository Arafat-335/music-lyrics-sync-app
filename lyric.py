import os
import re
import pygame
import tkinter as tk
from tkinter import filedialog, messagebox

class LyricPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Lyric Sync Player")
        self.root.geometry("600x400")
        self.root.configure(bg="#1e1e1e")

        # Initialize pygame mixer
        pygame.mixer.init()

        self.lyrics = [] # Will store tuples of (time_in_seconds, lyric_text)
        self.current_lyric_index = -1

        self.setup_ui()
        self.load_files()

    def setup_ui(self):
        # Title Label
        self.title_label = tk.Label(self.root, text="No song loaded", font=("Arial", 14, "bold"), fg="white", bg="#1e1e1e")
        self.title_label.pack(pady=10)

        # Lyric Display Area
        self.lyric_label = tk.Label(self.root, text="Waiting for playback...", font=("Arial", 18, "bold"), fg="#00ff00", bg="#1e1e1e", wraplength=550, justify="center")
        self.lyric_label.pack(expand=True, fill="both", padx=20, pady=20)

        # Control Frame
        control_frame = tk.Frame(self.root, bg="#1e1e1e")
        control_frame.pack(pady=10)

        self.play_btn = tk.Button(control_frame, text="Play", command=self.play, font=("Arial", 12), width=10, state="disabled")
        self.play_btn.pack(side="left", padx=10)

        self.stop_btn = tk.Button(control_frame, text="Stop", command=self.stop, font=("Arial", 12), width=10, state="disabled")
        self.stop_btn.pack(side="left", padx=10)

    def load_files(self):
        # Ask user to select an MP3 file
        audio_path = filedialog.askopenfilename(title="Select Audio File", filetypes=[("Audio Files", "*.mp3 *.wav *.ogg")])
        if not audio_path:
            return

        # Ask user to select the corresponding LRC file
        lrc_path = filedialog.askopenfilename(title="Select LRC Lyric File", filetypes=[("LRC Files", "*.lrc")])
        if not lrc_path:
            messagebox.showerror("Error", "Lyric file is required for synchronization.")
            return

        self.audio_path = audio_path
        self.parse_lrc(lrc_path)
        
        self.title_label.config(text=os.path.basename(audio_path))
        self.play_btn.config(state="normal")

    def parse_lrc(self, lrc_path):
        self.lyrics = []
        # Regex to match [mm:ss.xx] or [mm:ss.xxx]
        time_pattern = re.compile(r'\[(\d{2}):(\d{2})\.(\d{2,3})\](.*)')
        
        with open(lrc_path, 'r', encoding='utf-8') as f:
            for line in f:
                match = time_pattern.match(line.strip())
                if match:
                    minutes = int(match.group(1))
                    seconds = int(match.group(2))
                    milliseconds = int(match.group(3).ljust(3, '0')) # Ensure 3 digits
                    text = match.group(4).strip()
                    
                    # Convert to total seconds
                    total_seconds = minutes * 60 + seconds + (milliseconds / 1000.0)
                    self.lyrics.append((total_seconds, text))
        
        # Sort lyrics by time just in case the LRC file is out of order
        self.lyrics.sort(key=lambda x: x[0])

    def play(self):
        pygame.mixer.music.load(self.audio_path)
        pygame.mixer.music.play()
        self.play_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.update_lyrics()

    def stop(self):
        pygame.mixer.music.stop()
        self.play_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.lyric_label.config(text="Playback stopped")
        self.current_lyric_index = -1

    def update_lyrics(self):
        if not pygame.mixer.music.get_busy():
            self.stop()
            return

        # Get current playback time in seconds
        current_time = pygame.mixer.music.get_pos() / 1000.0

        # Find the correct lyric line
        new_index = self.current_lyric_index
        for i, (time_sec, text) in enumerate(self.lyrics):
            if current_time >= time_sec:
                new_index = i
            else:
                break # We've passed the current time

        # If the lyric line has changed, update the GUI
        if new_index != self.current_lyric_index and new_index != -1:
            self.current_lyric_index = new_index
            self.lyric_label.config(text=self.lyrics[self.current_lyric_index][1])

        # Schedule the next update in 100 milliseconds
        self.root.after(100, self.update_lyrics)

if __name__ == "__main__":
    root = tk.Tk()
    app = LyricPlayer(root)
    root.mainloop()