import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import threading
from src.audio_processor import AudioProcessor

class TimestampApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Playlist Timestamp Generator")
        self.root.geometry("600x500")
        
        self.mp4_path = tk.StringVar()
        self.tracks_dir = tk.StringVar()
        
        self.create_widgets()
        
    def create_widgets(self):
        # MP4 Selection
        frame_mp4 = tk.Frame(self.root)
        frame_mp4.pack(pady=10, padx=10, fill='x')
        
        tk.Label(frame_mp4, text="MP4 File:").pack(side='left')
        tk.Entry(frame_mp4, textvariable=self.mp4_path, width=40).pack(side='left', padx=5)
        tk.Button(frame_mp4, text="Browse", command=self.browse_mp4).pack(side='left')
        
        # Tracks Directory Selection
        frame_dir = tk.Frame(self.root)
        frame_dir.pack(pady=10, padx=10, fill='x')
        
        tk.Label(frame_dir, text="Tracks Folder:").pack(side='left')
        tk.Entry(frame_dir, textvariable=self.tracks_dir, width=40).pack(side='left', padx=5)
        tk.Button(frame_dir, text="Browse", command=self.browse_dir).pack(side='left')
        
        # Run Button
        self.btn_run = tk.Button(self.root, text="Generate Timestamps", command=self.start_processing, bg='#4CAF50', fg='white', font=('Arial', 12, 'bold'))
        self.btn_run.pack(pady=10)
        
        # Status Label
        self.status_label = tk.Label(self.root, text="Ready", fg="blue")
        self.status_label.pack()
        
        # Output Area
        self.output_text = scrolledtext.ScrolledText(self.root, height=15)
        self.output_text.pack(pady=10, padx=10, fill='both', expand=True)
        
    def browse_mp4(self):
        filename = filedialog.askopenfilename(filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")])
        if filename:
            self.mp4_path.set(filename)
            
    def browse_dir(self):
        dirname = filedialog.askdirectory()
        if dirname:
            self.tracks_dir.set(dirname)
            
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()
        
    def start_processing(self):
        mp4 = self.mp4_path.get()
        tracks = self.tracks_dir.get()
        
        if not mp4 or not tracks:
            messagebox.showwarning("Missing Input", "Please select both an MP4 file and a tracks directory.")
            return
            
        self.btn_run.config(state='disabled')
        self.output_text.delete(1.0, tk.END)
        
        # Run in separate thread to keep GUI responsive
        thread = threading.Thread(target=self.run_logic, args=(mp4, tracks))
        thread.start()
        
    def run_logic(self, mp4, tracks):
        processor = AudioProcessor(update_callback=self.update_status_threadsafe)
        try:
            result = processor.process(mp4, tracks)
            self.root.after(0, lambda: self.finish_processing(result))
        except Exception as e:
            self.root.after(0, lambda: self.finish_processing(f"Error: {str(e)}"))

    def update_status_threadsafe(self, message):
        self.root.after(0, lambda: self.update_status(message))
        
    def finish_processing(self, result):
        self.output_text.insert(tk.END, result)
        self.btn_run.config(state='normal')
        self.update_status("Completed")
