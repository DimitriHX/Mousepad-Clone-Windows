import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont
import os

class EditorTab(ttk.Frame):
    def __init__(self, parent, master_app, file_path=None, theme_colors=None, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.master_app = master_app
        self.file_path = file_path
        self.modified_flag = False
        self.is_loading = False
        
        # Default font settings
        self.font_family = "Consolas"
        self.font_size = 12
        self.editor_font = tkfont.Font(family=self.font_family, size=self.font_size)
        
        # Theme colors
        self.theme_colors = theme_colors or {
            "editor_bg": "#1e1e1e",
            "editor_fg": "#d4d4d4",
            "editor_cursor": "#ffffff",
            "editor_select": "#264f78",
            "linenum_bg": "#1e1e1e",
            "linenum_fg": "#858585"
        }
        
        # Configure layout grids
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)  # Editor column
        
        # 1. Line Numbers Canvas
        # We start with a fixed width, but it adjusts to content
        self.line_canvas = tk.Canvas(
            self, 
            width=50, 
            bg=self.theme_colors["linenum_bg"], 
            bd=0, 
            highlightthickness=0
        )
        self.line_canvas.grid(row=0, column=0, sticky="ns", padx=(0, 2))
        
        # 2. Text Editor
        # Enable undo by default
        self.text = tk.Text(
            self, 
            font=self.editor_font,
            bg=self.theme_colors["editor_bg"],
            fg=self.theme_colors["editor_fg"],
            insertbackground=self.theme_colors["editor_cursor"],
            selectbackground=self.theme_colors["editor_select"],
            undo=True,
            maxundo=100,
            autoseparators=True,
            wrap="none", # 'none' (word wrap off) or 'char'/'word' (word wrap on)
            bd=0,
            highlightthickness=0,
            padx=5,
            pady=5
        )
        self.text.grid(row=0, column=1, sticky="nsew")
        
        # 3. Vertical Scrollbar
        self.v_scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.on_scrollbar_scroll)
        self.v_scrollbar.grid(row=0, column=2, sticky="ns")
        
        # 4. Horizontal Scrollbar (only visible when word wrap is disabled)
        self.h_scrollbar = ttk.Scrollbar(self, orient="horizontal", command=self.text.xview)
        self.h_scrollbar.grid(row=1, column=1, sticky="ew")
        
        # Link scrolling
        self.text.config(
            yscrollcommand=self.on_text_scroll,
            xscrollcommand=self.h_scrollbar.set
        )
        
        # Key bindings and virtual event bindings
        self.text.bind("<<Modified>>", self.on_modified)
        self.text.bind("<KeyRelease>", self.on_key_release)
        self.text.bind("<ButtonRelease-1>", self.on_cursor_move)
        self.text.bind("<Configure>", self.on_configure)
        
        # Load file if provided
        if self.file_path:
            self.load_file(self.file_path)
        else:
            self.file_name = "Sin título"
            
        # Draw initial line numbers after idle
        self.after(50, self.update_line_numbers)

    def on_scrollbar_scroll(self, *args):
        """Handle scrollbar movements by scrolling the text widget."""
        self.text.yview(*args)
        self.update_line_numbers()

    def on_text_scroll(self, *args):
        """Handle scroll triggers from text widget (keyboard, mousewheel, typing)."""
        self.v_scrollbar.set(*args)
        self.update_line_numbers()

    def on_key_release(self, event=None):
        """Handle key releases to update status bar and line numbers."""
        self.on_cursor_move()
        self.update_line_numbers()

    def on_cursor_move(self, event=None):
        """Trigger update of the cursor position (Ln, Col) in status bar."""
        # Get line and column
        pos = self.text.index(tk.INSERT)
        line, col = pos.split(".")
        # col starts from 0 in Tkinter, but we display standard 1-based index
        col_num = int(col) + 1
        self.master_app.update_status_cursor(line, col_num)

    def on_configure(self, event=None):
        """Handle widget resize event to adjust line number rendering."""
        self.update_line_numbers()

    def load_file(self, file_path):
        """Reads file content and populates the text widget."""
        self.is_loading = True
        self.file_path = file_path
        self.file_name = os.path.basename(file_path)
        
        try:
            # First try UTF-8
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            # Fallback to ANSI / Windows-1252
            with open(file_path, "r", encoding="cp1252") as f:
                content = f.read()
                
        # Clear editor and insert contents
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        
        # Reset Undo/Redo stack
        self.text.edit_reset()
        
        # Reset modification status
        self.modified_flag = False
        self.text.edit_modified(False)
        self.is_loading = False
        
        self.update_line_numbers()
        self.on_cursor_move()

    def save_file(self, file_path):
        """Saves current text widget content to a file."""
        content = self.text.get("1.0", tk.END)
        # Tkinter adds an extra newline at the end, standard editor behavior is to drop it
        if content.endswith("\n"):
            content = content[:-1]
            
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        self.file_path = file_path
        self.file_name = os.path.basename(file_path)
        self.modified_flag = False
        self.text.edit_modified(False)
        self.master_app.update_tab_title(self)

    def on_modified(self, event=None):
        """Fires when text is changed inside the text widget."""
        if not self.is_loading:
            if self.text.edit_modified():
                if not self.modified_flag:
                    self.modified_flag = True
                    self.master_app.update_tab_title(self)
                # Reset Tkinter text modified status so it triggers on next change
                self.text.edit_modified(False)

    def update_line_numbers(self):
        """Calculates and draws line numbers based on the visible lines."""
        self.line_canvas.delete("all")
        
        # Retrieve fonts and colors
        fg_color = self.theme_colors["linenum_fg"]
        bg_color = self.theme_colors["linenum_bg"]
        self.line_canvas.configure(bg=bg_color)
        
        # Get start index of first visible line
        i = self.text.index("@0,0")
        
        # Calculate canvas width based on maximum line number
        last_line_num = int(self.text.index("end-1c").split(".")[0])
        digit_count = len(str(last_line_num))
        # Ensure minimum width for 2 digits (e.g. 50px)
        font_width = self.editor_font.measure("0")
        canvas_width = max(35, (digit_count * font_width) + 15)
        self.line_canvas.configure(width=canvas_width)
        
        # Loop through visible lines and draw numbers
        while True:
            dline = self.text.dlineinfo(i)
            if dline is None:
                break
            
            y = dline[1]
            h = dline[3]
            linenum = i.split(".")[0]
            
            # We only draw the line number on the canvas at the first segment of the physical line.
            # (i.e. not on wrapped segments).
            # If the index is equivalent to the start of the physical line, e.g. "line.0",
            # we draw the line number. If the start of the line is scrolled out of view,
            # we check if it is the first segment we encounter for this line.
            # Tkinter's index format is 'line.char'. If char is '0', it's the start.
            # Also, if we've scrolled a wrapped line, the top visible index might be e.g. "5.20".
            # In that case, we still want to draw "5" for this first visible segment of line 5.
            # So if it's the first time we see this line number, we draw it.
            is_start_of_line = i.endswith(".0")
            
            # Check if this line number was already drawn (highly relevant if we scroll a wrapped line)
            # In our loop, we step by physical lines, so we only see each physical line once anyway!
            
            # Draw line number (right-aligned)
            self.line_canvas.create_text(
                canvas_width - 8, 
                y + h / 2, 
                anchor="ne", 
                text=linenum, 
                fill=fg_color, 
                font=self.editor_font
            )
            
            # Step to the next physical line
            i = self.text.index(f"{linenum}.0 + 1 line")

    def zoom(self, factor):
        """Zooms the text editor font by the given factor (+1, -1, or 0 to reset)."""
        if factor == 0:
            self.font_size = 12
        else:
            self.font_size = max(6, min(48, self.font_size + factor))
            
        self.editor_font.configure(size=self.font_size)
        # Redraw line numbers and trigger update
        self.after_idle(self.update_line_numbers)

    def set_word_wrap(self, enabled):
        """Enables or disables word wrapping."""
        if enabled:
            self.text.configure(wrap="word")
            self.h_scrollbar.grid_remove()  # Hide horizontal scrollbar
        else:
            self.text.configure(wrap="none")
            self.h_scrollbar.grid(row=1, column=1, sticky="ew")  # Show horizontal scrollbar
        self.after_idle(self.update_line_numbers)

    def set_theme(self, theme_colors):
        """Applies light or dark colors to all sub-elements of this tab."""
        self.theme_colors = theme_colors
        
        self.text.configure(
            bg=self.theme_colors["editor_bg"],
            fg=self.theme_colors["editor_fg"],
            insertbackground=self.theme_colors["editor_cursor"],
            selectbackground=self.theme_colors["editor_select"]
        )
        self.line_canvas.configure(bg=self.theme_colors["linenum_bg"])
        self.update_line_numbers()
