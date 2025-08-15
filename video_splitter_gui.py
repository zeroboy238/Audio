#!/usr/bin/env python3
"""
Video Auto-Splitter GUI
Graphical user interface for the video auto-splitter application.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import sys
from pathlib import Path

from video_splitter import VideoAutoSplitter


class VideoSplitterGUI:
    """
    GUI application for video auto-splitter.
    """
    
    def __init__(self, root):
        """Initialize the GUI application."""
        self.root = root
        self.root.title("Video Auto-Splitter & Beat Matcher")
        self.root.geometry("800x700")
        
        # Application instance
        self.app = VideoAutoSplitter()
        
        # Variables
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.pitch_threshold = tk.DoubleVar(value=6.0)
        self.min_segment_length = tk.DoubleVar(value=1.0)
        self.target_tempo = tk.DoubleVar(value=120.0)
        self.beat_match_tolerance = tk.DoubleVar(value=5.0)
        self.keep_high_pitch = tk.BooleanVar(value=False)
        self.visualize = tk.BooleanVar(value=True)
        self.auto_tempo = tk.BooleanVar(value=True)
        
        # Processing state
        self.processing = False
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create and layout GUI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        row = 0
        
        # Title
        title_label = ttk.Label(main_frame, text="Video Auto-Splitter & Beat Matcher", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=row, column=0, columnspan=3, pady=(0, 20))
        row += 1
        
        # Input file selection
        ttk.Label(main_frame, text="Input Video:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.input_path, width=50).grid(row=row, column=1, 
                                                                           sticky=(tk.W, tk.E), pady=5, padx=(5, 5))
        ttk.Button(main_frame, text="Browse", command=self.browse_input).grid(row=row, column=2, pady=5)
        row += 1
        
        # Output file selection
        ttk.Label(main_frame, text="Output Video:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.output_path, width=50).grid(row=row, column=1, 
                                                                            sticky=(tk.W, tk.E), pady=5, padx=(5, 5))
        ttk.Button(main_frame, text="Browse", command=self.browse_output).grid(row=row, column=2, pady=5)
        row += 1
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=3, 
                                                           sticky=(tk.W, tk.E), pady=20)
        row += 1
        
        # Settings frame
        settings_frame = ttk.LabelFrame(main_frame, text="Processing Settings", padding="10")
        settings_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        settings_frame.columnconfigure(1, weight=1)
        row += 1
        
        settings_row = 0
        
        # Pitch threshold
        ttk.Label(settings_frame, text="Pitch Threshold (dB):").grid(row=settings_row, column=0, sticky=tk.W, pady=3)
        pitch_frame = ttk.Frame(settings_frame)
        pitch_frame.grid(row=settings_row, column=1, sticky=(tk.W, tk.E), pady=3, padx=(5, 0))
        ttk.Scale(pitch_frame, from_=1.0, to=15.0, variable=self.pitch_threshold, 
                 orient='horizontal').pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(pitch_frame, textvariable=self.pitch_threshold, width=6).pack(side=tk.RIGHT, padx=(5, 0))
        settings_row += 1
        
        # Minimum segment length
        ttk.Label(settings_frame, text="Min Segment Length (s):").grid(row=settings_row, column=0, sticky=tk.W, pady=3)
        length_frame = ttk.Frame(settings_frame)
        length_frame.grid(row=settings_row, column=1, sticky=(tk.W, tk.E), pady=3, padx=(5, 0))
        ttk.Scale(length_frame, from_=0.1, to=5.0, variable=self.min_segment_length, 
                 orient='horizontal').pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(length_frame, textvariable=self.min_segment_length, width=6).pack(side=tk.RIGHT, padx=(5, 0))
        settings_row += 1
        
        # Auto tempo checkbox
        ttk.Checkbutton(settings_frame, text="Auto-detect tempo", 
                       variable=self.auto_tempo, command=self.toggle_tempo).grid(row=settings_row, column=0, 
                                                                                 columnspan=2, sticky=tk.W, pady=3)
        settings_row += 1
        
        # Target tempo
        self.tempo_label = ttk.Label(settings_frame, text="Target Tempo (BPM):")
        self.tempo_label.grid(row=settings_row, column=0, sticky=tk.W, pady=3)
        tempo_frame = ttk.Frame(settings_frame)
        tempo_frame.grid(row=settings_row, column=1, sticky=(tk.W, tk.E), pady=3, padx=(5, 0))
        self.tempo_scale = ttk.Scale(tempo_frame, from_=60.0, to=200.0, variable=self.target_tempo, 
                                    orient='horizontal')
        self.tempo_scale.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.tempo_value = ttk.Label(tempo_frame, textvariable=self.target_tempo, width=6)
        self.tempo_value.pack(side=tk.RIGHT, padx=(5, 0))
        settings_row += 1
        
        # Beat match tolerance
        ttk.Label(settings_frame, text="Beat Match Tolerance (BPM):").grid(row=settings_row, column=0, sticky=tk.W, pady=3)
        tolerance_frame = ttk.Frame(settings_frame)
        tolerance_frame.grid(row=settings_row, column=1, sticky=(tk.W, tk.E), pady=3, padx=(5, 0))
        ttk.Scale(tolerance_frame, from_=1.0, to=15.0, variable=self.beat_match_tolerance, 
                 orient='horizontal').pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(tolerance_frame, textvariable=self.beat_match_tolerance, width=6).pack(side=tk.RIGHT, padx=(5, 0))
        settings_row += 1
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Options", padding="10")
        options_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        row += 1
        
        ttk.Checkbutton(options_frame, text="Keep high-pitch segments (process instead of remove)", 
                       variable=self.keep_high_pitch).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Save analysis visualization", 
                       variable=self.visualize).pack(anchor=tk.W, pady=2)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=row, column=0, columnspan=3, pady=20)
        row += 1
        
        self.analyze_btn = ttk.Button(buttons_frame, text="Analyze Only", command=self.analyze_only, width=15)
        self.analyze_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.process_btn = ttk.Button(buttons_frame, text="Process Video", command=self.process_video, width=15)
        self.process_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_btn = ttk.Button(buttons_frame, text="Stop", command=self.stop_processing, 
                                  width=10, state='disabled')
        self.stop_btn.pack(side=tk.LEFT)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        row += 1
        
        # Log output
        log_frame = ttk.LabelFrame(main_frame, text="Processing Log", padding="5")
        log_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(row, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, state='disabled')
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Initialize tempo state
        self.toggle_tempo()
        
    def toggle_tempo(self):
        """Toggle tempo controls based on auto-detect setting."""
        if self.auto_tempo.get():
            self.tempo_label.configure(state='disabled')
            self.tempo_scale.configure(state='disabled')
            self.tempo_value.configure(state='disabled')
        else:
            self.tempo_label.configure(state='normal')
            self.tempo_scale.configure(state='normal')
            self.tempo_value.configure(state='normal')
    
    def browse_input(self):
        """Browse for input video file."""
        filename = filedialog.askopenfilename(
            title="Select Input Video",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.input_path.set(filename)
            # Auto-generate output filename
            if not self.output_path.get():
                input_dir = os.path.dirname(filename)
                input_name = os.path.splitext(os.path.basename(filename))[0]
                output_file = os.path.join(input_dir, f"{input_name}_processed.mp4")
                self.output_path.set(output_file)
    
    def browse_output(self):
        """Browse for output video file."""
        filename = filedialog.asksaveasfilename(
            title="Save Output Video As",
            defaultextension=".mp4",
            filetypes=[
                ("MP4 files", "*.mp4"),
                ("AVI files", "*.avi"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.output_path.set(filename)
    
    def log_message(self, message):
        """Add message to log display."""
        self.log_text.configure(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.configure(state='disabled')
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        """Clear the log display."""
        self.log_text.configure(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.configure(state='disabled')
    
    def validate_inputs(self):
        """Validate user inputs."""
        if not self.input_path.get():
            messagebox.showerror("Error", "Please select an input video file.")
            return False
        
        if not os.path.exists(self.input_path.get()):
            messagebox.showerror("Error", "Input video file does not exist.")
            return False
        
        return True
    
    def analyze_only(self):
        """Run analysis only without processing."""
        if not self.validate_inputs():
            return
        
        if self.processing:
            return
        
        self.processing = True
        self.start_processing_ui()
        
        def run_analysis():
            try:
                self.clear_log()
                self.log_message("Starting audio analysis...")
                
                # Redirect stdout to capture print statements
                import io
                import sys
                
                old_stdout = sys.stdout
                sys.stdout = mystdout = io.StringIO()
                
                try:
                    result = self.app.analyze_only(
                        input_path=self.input_path.get(),
                        pitch_threshold=self.pitch_threshold.get(),
                        save_visualization=self.visualize.get()
                    )
                    
                    # Get captured output
                    output = mystdout.getvalue()
                    for line in output.split('\n'):
                        if line.strip():
                            self.log_message(line)
                    
                    self.log_message(f"\nAnalysis complete!")
                    self.log_message(f"Found {len(result['segments'])} high-pitch segments")
                    
                    if self.visualize.get():
                        viz_path = os.path.splitext(self.input_path.get())[0] + "_analysis.png"
                        if os.path.exists(viz_path):
                            self.log_message(f"Visualization saved: {viz_path}")
                
                finally:
                    sys.stdout = old_stdout
                
            except Exception as e:
                self.log_message(f"Error during analysis: {str(e)}")
                messagebox.showerror("Error", f"Analysis failed: {str(e)}")
            finally:
                self.processing = False
                self.stop_processing_ui()
        
        # Run in separate thread
        thread = threading.Thread(target=run_analysis)
        thread.daemon = True
        thread.start()
    
    def process_video(self):
        """Process the video file."""
        if not self.validate_inputs():
            return
        
        if not self.output_path.get():
            messagebox.showerror("Error", "Please specify an output file.")
            return
        
        if self.processing:
            return
        
        self.processing = True
        self.start_processing_ui()
        
        def run_processing():
            try:
                self.clear_log()
                self.log_message("Starting video processing...")
                
                # Redirect stdout to capture print statements
                import io
                import sys
                
                old_stdout = sys.stdout
                sys.stdout = mystdout = io.StringIO()
                
                try:
                    # Prepare arguments
                    target_tempo = None if self.auto_tempo.get() else self.target_tempo.get()
                    
                    result = self.app.process_video(
                        input_path=self.input_path.get(),
                        output_path=self.output_path.get(),
                        pitch_threshold=self.pitch_threshold.get(),
                        min_segment_length=self.min_segment_length.get(),
                        target_tempo=target_tempo,
                        beat_match_tolerance=self.beat_match_tolerance.get(),
                        keep_high_pitch=self.keep_high_pitch.get(),
                        visualize=self.visualize.get()
                    )
                    
                    # Get captured output
                    output = mystdout.getvalue()
                    for line in output.split('\n'):
                        if line.strip():
                            self.log_message(line)
                    
                    self.log_message(f"\nProcessing complete!")
                    self.log_message(f"Output saved to: {result}")
                    
                    messagebox.showinfo("Success", f"Video processing complete!\nOutput: {result}")
                
                finally:
                    sys.stdout = old_stdout
                
            except Exception as e:
                self.log_message(f"Error during processing: {str(e)}")
                messagebox.showerror("Error", f"Processing failed: {str(e)}")
            finally:
                self.processing = False
                self.stop_processing_ui()
        
        # Run in separate thread
        thread = threading.Thread(target=run_processing)
        thread.daemon = True
        thread.start()
    
    def start_processing_ui(self):
        """Update UI for processing state."""
        self.analyze_btn.configure(state='disabled')
        self.process_btn.configure(state='disabled')
        self.stop_btn.configure(state='normal')
        self.progress.start()
    
    def stop_processing_ui(self):
        """Update UI for stopped state."""
        self.analyze_btn.configure(state='normal')
        self.process_btn.configure(state='normal')
        self.stop_btn.configure(state='disabled')
        self.progress.stop()
    
    def stop_processing(self):
        """Stop current processing (placeholder - actual implementation would need thread interruption)."""
        self.log_message("Stop requested (processing will complete current operation)...")
        self.processing = False


def main():
    """Main entry point for the GUI application."""
    root = tk.Tk()
    app = VideoSplitterGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()