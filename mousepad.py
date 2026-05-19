import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog
import os

from editor_tab import EditorTab

# Define the color palettes
THEMES = {
    "dark": {
        "name": "dark",
        "bg": "#252526",
        "fg": "#ffffff",
        "border": "#3e3e3f",
        "editor_bg": "#1e1e1e",
        "editor_fg": "#d4d4d4",
        "editor_cursor": "#ffffff",
        "editor_select": "#264f78",
        "linenum_bg": "#1e1e1e",
        "linenum_fg": "#858585",
        "tab_bg": "#2d2d2d",
        "tab_fg": "#cccccc",
        "tab_active_bg": "#1e1e1e",
        "tab_active_fg": "#ffffff",
        "status_bg": "#007acc",
        "status_fg": "#ffffff",
        "panel_bg": "#252526",
        "panel_fg": "#ffffff",
        "input_bg": "#3c3c3c",
        "input_fg": "#ffffff",
        "menu_bg": "#2d2d2d",
        "menu_fg": "#ffffff"
    },
    "light": {
        "name": "light",
        "bg": "#f3f3f3",
        "fg": "#000000",
        "border": "#e4e4e4",
        "editor_bg": "#ffffff",
        "editor_fg": "#000000",
        "editor_cursor": "#000000",
        "editor_select": "#add6ff",
        "linenum_bg": "#f3f3f3",
        "linenum_fg": "#787878",
        "tab_bg": "#e4e4e4",
        "tab_fg": "#555555",
        "tab_active_bg": "#ffffff",
        "tab_active_fg": "#000000",
        "status_bg": "#007acc",
        "status_fg": "#ffffff",
        "panel_bg": "#f3f3f3",
        "panel_fg": "#000000",
        "input_bg": "#ffffff",
        "input_fg": "#000000",
        "menu_bg": "#ffffff",
        "menu_fg": "#000000"
    }
}

class MousepadApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Mousepad")
        self.geometry("900x600")
        self.minsize(600, 400)
        
        # Application Settings (Defaults)
        self.current_theme = "dark"
        self.word_wrap = False
        self.line_numbers = True
        
        # Configure standard styling base
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        
        # UI Component holders
        self.notebook = None
        self.toolbar = None
        self.status_bar = None
        self.find_panel = None
        
        # Setup GUI Elements
        self.setup_layout()
        self.setup_menu()
        self.setup_keyboard_shortcuts()
        
        # Load the default theme colors
        self.apply_theme(self.current_theme)
        
        # Open an initial empty tab
        self.new_tab()
        
        # Bind close window protocol
        self.protocol("WM_DELETE_WINDOW", self.exit_app)

    def setup_layout(self):
        """Creates the principal layout containing the Toolbar, Editor notebook, Find panel, and Status bar."""
        # Main container
        self.main_container = ttk.Frame(self)
        self.main_container.pack(fill="both", expand=True)
        
        # 1. Toolbar Frame
        self.toolbar = tk.Frame(self.main_container, bd=0, height=35)
        self.toolbar.pack(side="top", fill="x")
        self.setup_toolbar()
        
        # Subtle horizontal divider below toolbar
        self.toolbar_divider = tk.Frame(self.main_container, height=1)
        self.toolbar_divider.pack(side="top", fill="x")
        
        # 2. Integrated Find Panel (initially hidden)
        self.find_panel = tk.Frame(self.main_container, bd=0, padx=10, pady=6)
        self.setup_find_panel()
        
        # 3. Tab notebook
        self.notebook = ttk.Notebook(self.main_container)
        self.notebook.pack(side="top", fill="both", expand=True)
        
        # Bind events
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        self.notebook.bind("<Button-2>", self.on_middle_click_tab) # Middle click closes tabs
        
        # 4. Status Bar Frame
        self.status_bar = tk.Frame(self.main_container, bd=0, height=22, padx=10, pady=2)
        self.status_bar.pack(side="bottom", fill="x")
        self.setup_status_bar()

    def setup_toolbar(self):
        """Builds buttons inside the toolbar using modern, flat styled components."""
        # Simple method to register custom buttons
        self.toolbar_buttons = []
        
        # We will populate these inside the apply_theme function since they depend heavily on theme backgrounds.
        pass

    def setup_find_panel(self):
        """Creates a hidden Find & Replace panel aligned horizontally."""
        # Configure layout inside find panel
        for col in range(8):
            self.find_panel.grid_columnconfigure(col, weight=0)
        self.find_panel.grid_columnconfigure(2, weight=1) # elastic spacer
        
        # Find fields
        lbl_buscar = tk.Label(self.find_panel, text="Buscar:", font=("Segoe UI", 9))
        lbl_buscar.grid(row=0, column=0, sticky="w", padx=(0, 5))
        
        self.find_entry = tk.Entry(self.find_panel, font=("Segoe UI", 9), width=25)
        self.find_entry.grid(row=0, column=1, sticky="w", padx=(0, 10))
        self.find_entry.bind("<Return>", lambda e: self.find_next())
        
        # Replace fields
        lbl_reemplazar = tk.Label(self.find_panel, text="Reemplazar con:", font=("Segoe UI", 9))
        lbl_reemplazar.grid(row=0, column=3, sticky="w", padx=(0, 5))
        
        self.replace_entry = tk.Entry(self.find_panel, font=("Segoe UI", 9), width=25)
        self.replace_entry.grid(row=0, column=4, sticky="w", padx=(0, 10))
        
        # Action Buttons
        self.btn_find_next = tk.Button(
            self.find_panel, text="Buscar siguiente", font=("Segoe UI", 9), command=self.find_next, relief="groove"
        )
        self.btn_find_next.grid(row=0, column=5, sticky="w", padx=(0, 5))
        
        self.btn_replace = tk.Button(
            self.find_panel, text="Reemplazar", font=("Segoe UI", 9), command=self.replace_text, relief="groove"
        )
        self.btn_replace.grid(row=0, column=6, sticky="w", padx=(0, 5))
        
        self.btn_replace_all = tk.Button(
            self.find_panel, text="Reemplazar todo", font=("Segoe UI", 9), command=self.replace_all_text, relief="groove"
        )
        self.btn_replace_all.grid(row=0, column=7, sticky="w", padx=(0, 10))
        
        # Close Button
        self.btn_close_find = tk.Button(
            self.find_panel, text="✕", font=("Segoe UI", 9, "bold"), command=self.hide_find_panel, 
            relief="flat", bd=0, cursor="hand2"
        )
        self.btn_close_find.grid(row=0, column=8, sticky="e")

    def setup_status_bar(self):
        """Creates labels inside the bottom status bar."""
        self.status_message = tk.Label(self.status_bar, text="Listo", font=("Segoe UI", 9), anchor="w")
        self.status_message.pack(side="left", fill="x", expand=True)
        
        self.status_cursor = tk.Label(self.status_bar, text="Lín 1, Col 1 | UTF-8", font=("Segoe UI", 9), anchor="e")
        self.status_cursor.pack(side="right")

    def setup_menu(self):
        """Initializes the window menu system."""
        self.menubar = tk.Menu(self)
        
        # File Menu
        self.file_menu = tk.Menu(self.menubar, tearoff=0)
        self.file_menu.add_command(label="Nuevo", accelerator="Ctrl+N", command=self.new_tab)
        self.file_menu.add_command(label="Abrir...", accelerator="Ctrl+O", command=self.open_file_dialog)
        self.file_menu.add_command(label="Guardar", accelerator="Ctrl+S", command=self.save_current_file)
        self.file_menu.add_command(label="Guardar como...", accelerator="Ctrl+Shift+S", command=self.save_current_file_as)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Cerrar pestaña", accelerator="Ctrl+W", command=self.close_current_tab)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Salir", accelerator="Ctrl+Q", command=self.exit_app)
        self.menubar.add_cascade(label="Archivo", menu=self.file_menu)
        
        # Edit Menu
        self.edit_menu = tk.Menu(self.menubar, tearoff=0)
        self.edit_menu.add_command(label="Deshacer", accelerator="Ctrl+Z", command=self.undo_action)
        self.edit_menu.add_command(label="Rehacer", accelerator="Ctrl+Y", command=self.redo_action)
        self.edit_menu.add_separator()
        self.edit_menu.add_command(label="Cortar", accelerator="Ctrl+X", command=self.cut_action)
        self.edit_menu.add_command(label="Copiar", accelerator="Ctrl+C", command=self.copy_action)
        self.edit_menu.add_command(label="Pegar", accelerator="Ctrl+V", command=self.paste_action)
        self.edit_menu.add_separator()
        self.edit_menu.add_command(label="Seleccionar todo", accelerator="Ctrl+A", command=self.select_all_action)
        self.edit_menu.add_command(label="Buscar y reemplazar...", accelerator="Ctrl+F", command=self.show_find_panel)
        self.menubar.add_cascade(label="Editar", menu=self.edit_menu)
        
        # View Menu
        self.view_menu = tk.Menu(self.menubar, tearoff=0)
        
        self.line_nums_var = tk.BooleanVar(value=self.line_numbers)
        self.view_menu.add_checkbutton(
            label="Mostrar números de línea", 
            variable=self.line_nums_var, 
            command=self.toggle_line_numbers
        )
        
        self.word_wrap_var = tk.BooleanVar(value=self.word_wrap)
        self.view_menu.add_checkbutton(
            label="Ajuste de línea", 
            variable=self.word_wrap_var, 
            command=self.toggle_word_wrap
        )
        
        self.view_menu.add_separator()
        
        # Zoom Submenu
        self.zoom_menu = tk.Menu(self.view_menu, tearoff=0)
        self.zoom_menu.add_command(label="Acercar", accelerator="Ctrl++", command=lambda: self.zoom_tabs(1))
        self.zoom_menu.add_command(label="Alejar", accelerator="Ctrl+-", command=lambda: self.zoom_tabs(-1))
        self.zoom_menu.add_command(label="Restablecer zoom", accelerator="Ctrl+0", command=lambda: self.zoom_tabs(0))
        self.view_menu.add_cascade(label="Zoom", menu=self.zoom_menu)
        
        self.view_menu.add_separator()
        self.view_menu.add_command(label="Alternar Tema Claro/Oscuro", accelerator="Ctrl+T", command=self.toggle_theme)
        
        self.menubar.add_cascade(label="Ver", menu=self.view_menu)
        
        # Help Menu
        self.help_menu = tk.Menu(self.menubar, tearoff=0)
        self.help_menu.add_command(label="Acerca de Mousepad...", command=self.show_about_dialog)
        self.menubar.add_cascade(label="Ayuda", menu=self.help_menu)
        
        self.config(menu=self.menubar)

    def setup_keyboard_shortcuts(self):
        """Binds global keys to actions."""
        self.bind("<Control-n>", lambda e: self.new_tab())
        self.bind("<Control-o>", lambda e: self.open_file_dialog())
        self.bind("<Control-s>", lambda e: self.save_current_file())
        self.bind("<Control-Shift-S>", lambda e: self.save_current_file_as())
        self.bind("<Control-Shift-s>", lambda e: self.save_current_file_as())
        self.bind("<Control-w>", lambda e: self.close_current_tab())
        self.bind("<Control-f>", lambda e: self.show_find_panel())
        self.bind("<Control-q>", lambda e: self.exit_app())
        self.bind("<Control-t>", lambda e: self.toggle_theme())
        
        # Zooms
        self.bind("<Control-plus>", lambda e: self.zoom_tabs(1))
        self.bind("<Control-minus>", lambda e: self.zoom_tabs(-1))
        self.bind("<Control-Key-0>", lambda e: self.zoom_tabs(0))
        # Support keypad and standard keyboard variations
        self.bind("<Control-KP_Add>", lambda e: self.zoom_tabs(1))
        self.bind("<Control-KP_Subtract>", lambda e: self.zoom_tabs(-1))
        self.bind("<Control-equal>", lambda e: self.zoom_tabs(1)) # Ctrl+= is commonly typed on standard Spanish keyboards for "+"

    def apply_theme(self, theme_name):
        """Recolors the application and updates current style layout according to theme_name."""
        self.current_theme = theme_name
        colors = THEMES[theme_name]
        
        # Root window backgrounds
        self.configure(bg=colors["bg"])
        self.main_container.configure(style="TFrame")
        self.toolbar_divider.configure(bg=colors["border"])
        
        # 1. Update TTK Global Styles
        self.style.configure("TFrame", background=colors["bg"])
        
        # Notebook styling
        self.style.configure("TNotebook", background=colors["bg"], borderwidth=0)
        self.style.configure(
            "TNotebook.Tab", 
            background=colors["tab_bg"], 
            foreground=colors["tab_fg"], 
            padding=[12, 6], 
            font=("Segoe UI", 9),
            borderwidth=0
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", colors["tab_active_bg"]), ("active", colors["border"])],
            foreground=[("selected", colors["tab_active_fg"])]
        )
        
        # 2. Update Menus (Note: Tkinter standard menu coloring has limited native customization on Windows,
        # but we configure it where supported)
        menu_bg = colors["menu_bg"]
        menu_fg = colors["menu_fg"]
        self.menubar.configure(bg=menu_bg, fg=menu_fg)
        self.file_menu.configure(bg=menu_bg, fg=menu_fg, activebackground=colors["status_bg"])
        self.edit_menu.configure(bg=menu_bg, fg=menu_fg, activebackground=colors["status_bg"])
        self.view_menu.configure(bg=menu_bg, fg=menu_fg, activebackground=colors["status_bg"])
        self.zoom_menu.configure(bg=menu_bg, fg=menu_fg, activebackground=colors["status_bg"])
        self.help_menu.configure(bg=menu_bg, fg=menu_fg, activebackground=colors["status_bg"])
        
        # 3. Redraw Flat Toolbar
        for child in self.toolbar.winfo_children():
            child.destroy()
            
        self.toolbar.configure(bg=colors["bg"])
        
        # Add flat toolbar buttons with modern padding
        self.btn_new = self.create_flat_button("📄 Nuevo", self.new_tab, colors)
        self.btn_new.pack(side="left", padx=(5, 2), pady=3)
        
        self.btn_open = self.create_flat_button("📂 Abrir", self.open_file_dialog, colors)
        self.btn_open.pack(side="left", padx=2, pady=3)
        
        self.btn_save = self.create_flat_button("💾 Guardar", self.save_current_file, colors)
        self.btn_save.pack(side="left", padx=2, pady=3)
        
        self.btn_close = self.create_flat_button("✕ Cerrar", self.close_current_tab, colors)
        self.btn_close.pack(side="left", padx=2, pady=3)
        
        # Vertical Separator
        lbl_sep1 = tk.Label(self.toolbar, text="|", fg=colors["border"], bg=colors["bg"], font=("Segoe UI", 12))
        lbl_sep1.pack(side="left", padx=5)
        
        self.btn_zoom_in = self.create_flat_button("➕ Zoom", lambda: self.zoom_tabs(1), colors)
        self.btn_zoom_in.pack(side="left", padx=2, pady=3)
        
        self.btn_zoom_out = self.create_flat_button("➖ Zoom", lambda: self.zoom_tabs(-1), colors)
        self.btn_zoom_out.pack(side="left", padx=2, pady=3)
        
        lbl_sep2 = tk.Label(self.toolbar, text="|", fg=colors["border"], bg=colors["bg"], font=("Segoe UI", 12))
        lbl_sep2.pack(side="left", padx=5)
        
        theme_icon = "☀️ Modo Claro" if theme_name == "dark" else "🌙 Modo Oscuro"
        self.btn_theme = self.create_flat_button(theme_icon, self.toggle_theme, colors)
        self.btn_theme.pack(side="left", padx=2, pady=3)
        
        # 4. Update Find Panel colors
        self.find_panel.configure(bg=colors["panel_bg"])
        for child in self.find_panel.winfo_children():
            if isinstance(child, tk.Label):
                child.configure(bg=colors["panel_bg"], fg=colors["panel_fg"])
            elif isinstance(child, tk.Entry):
                child.configure(bg=colors["input_bg"], fg=colors["input_fg"], insertbackground=colors["panel_fg"], 
                                highlightbackground=colors["border"], highlightcolor=colors["status_bg"])
            elif isinstance(child, tk.Button):
                if child == self.btn_close_find:
                    child.configure(bg=colors["panel_bg"], fg=colors["panel_fg"], activebackground=colors["border"], activeforeground=colors["panel_fg"])
                else:
                    child.configure(bg=colors["bg"], fg=colors["fg"], activebackground=colors["border"], activeforeground=colors["fg"], relief="flat", bd=0, padx=6, pady=3)
                    child.bind("<Enter>", lambda e, b=child: b.config(bg=colors["border"]))
                    child.bind("<Leave>", lambda e, b=child: b.config(bg=colors["bg"]))
                    
        # 5. Update Status Bar
        self.status_bar.configure(bg=colors["status_bg"])
        self.status_message.configure(bg=colors["status_bg"], fg=colors["status_fg"])
        self.status_cursor.configure(bg=colors["status_bg"], fg=colors["status_fg"])
        
        # 6. Apply to all open EditorTabs
        for tab_id in self.notebook.tabs():
            tab = self.notebook.nametowidget(tab_id)
            tab.set_theme({
                "editor_bg": colors["editor_bg"],
                "editor_fg": colors["editor_fg"],
                "editor_cursor": colors["editor_cursor"],
                "editor_select": colors["editor_select"],
                "linenum_bg": colors["linenum_bg"],
                "linenum_fg": colors["linenum_fg"]
            })

    def create_flat_button(self, text, command, colors):
        """Creates a flat button with hover animations for the toolbar."""
        btn = tk.Button(
            self.toolbar,
            text=text,
            command=command,
            bg=colors["bg"],
            fg=colors["fg"],
            activebackground=colors["border"],
            activeforeground=colors["fg"],
            font=("Segoe UI", 9),
            relief="flat",
            bd=0,
            padx=8,
            pady=3,
            cursor="hand2"
        )
        # Bind hover events
        btn.bind("<Enter>", lambda e: btn.config(bg=colors["border"]))
        btn.bind("<Leave>", lambda e: btn.config(bg=colors["bg"]))
        return btn

    # Tab Operations
    def new_tab(self, file_path=None):
        """Creates a new EditorTab, appends it to the notebook, and shifts focus."""
        colors = THEMES[self.current_theme]
        theme_colors = {
            "editor_bg": colors["editor_bg"],
            "editor_fg": colors["editor_fg"],
            "editor_cursor": colors["editor_cursor"],
            "editor_select": colors["editor_select"],
            "linenum_bg": colors["linenum_bg"],
            "linenum_fg": colors["linenum_fg"]
        }
        
        tab = EditorTab(self.notebook, self, file_path=file_path, theme_colors=theme_colors)
        
        # Configure global preferences on new tab
        tab.set_word_wrap(self.word_wrap)
        # Show/Hide line numbers canvas
        if not self.line_numbers:
            tab.line_canvas.grid_remove()
            
        # Add to notebook
        self.notebook.add(tab, text=tab.file_name)
        # Select (focus) new tab
        self.notebook.select(tab)
        
        # Set focus inside text editor
        tab.text.focus_set()
        
        # Update window title
        self.update_window_title(tab)
        
        # Set status message
        if file_path:
            self.set_status_message(f"Archivo abierto: {file_path}")
        else:
            self.set_status_message("Nueva pestaña creada.")

    def get_current_tab(self):
        """Returns the active EditorTab widget or None if notebook is empty."""
        try:
            current_tab_id = self.notebook.select()
            if current_tab_id:
                return self.notebook.nametowidget(current_tab_id)
        except tk.TclError:
            pass
        return None

    def on_tab_changed(self, event=None):
        """Handles switching between tabs."""
        tab = self.get_current_tab()
        if tab:
            self.update_window_title(tab)
            tab.on_cursor_move()
            tab.update_line_numbers()

    def on_middle_click_tab(self, event):
        """Permits closing a tab via middle clicking on it."""
        clicked_element = self.notebook.identify(event.x, event.y)
        if "label" in clicked_element:
            index = self.notebook.index(f"@{event.x},{event.y}")
            self.close_tab_at(index)

    def update_tab_title(self, tab):
        """Appends/removes dirty indicator (*) to the notebook tab title."""
        # Find index of this tab
        try:
            tab_index = self.notebook.index(tab)
            prefix = "*" if tab.modified_flag else ""
            self.notebook.tab(tab_index, text=f"{prefix}{tab.file_name}")
            # Update title bar if it's the current tab
            if self.get_current_tab() == tab:
                self.update_window_title(tab)
        except tk.TclError:
            pass

    def update_window_title(self, tab):
        """Refreshes main window title to reflect file name and state."""
        prefix = "*" if tab.modified_flag else ""
        file_path_info = tab.file_path if tab.file_path else "Sin título"
        self.title(f"{prefix}{os.path.basename(file_path_info)} - Mousepad ({os.path.dirname(file_path_info) if tab.file_path else 'Editor de notas'})")

    def close_current_tab(self):
        """Closes the actively focused tab."""
        if not self.notebook.tabs():
            return
        current_index = self.notebook.index("current")
        self.close_tab_at(current_index)

    def close_tab_at(self, index):
        """Closes a tab at the specified index, handling unsaved modifications check."""
        tab = self.notebook.nametowidget(self.notebook.tabs()[index])
        
        if tab.modified_flag:
            # Highlight this tab first so the user sees which one they are closing
            self.notebook.select(index)
            ans = messagebox.askyesnocancel(
                "Guardar cambios",
                f"El archivo '{tab.file_name}' ha sido modificado.\n¿Deseas guardar los cambios antes de cerrar?",
                parent=self
            )
            if ans is True: # Save
                saved = self.save_tab(tab)
                if not saved:
                    return # User canceled save file dialog, abort close
            elif ans is None: # Cancel
                return # Abort close
                
        # Remove the tab
        self.notebook.forget(index)
        
        # Make sure at least one empty tab remains open
        if not self.notebook.tabs():
            self.new_tab()

    # File actions
    def open_file_dialog(self):
        """Opens a file dialog to read text files into tabs."""
        file_paths = filedialog.askopenfilenames(
            parent=self,
            filetypes=[("Archivos de texto", "*.txt;*.md;*.py;*.json;*.html;*.css;*.js"), ("Todos los archivos", "*.*")]
        )
        if file_paths:
            for path in file_paths:
                self.open_file_path(path)

    def open_file_path(self, path):
        """Safely opens a file path, ensuring it is not already loaded."""
        # 1. Check if already open
        for tab_id in self.notebook.tabs():
            tab = self.notebook.nametowidget(tab_id)
            if tab.file_path and os.path.abspath(tab.file_path) == os.path.abspath(path):
                self.notebook.select(tab_id)
                self.set_status_message(f"Se cambió al archivo ya abierto: {tab.file_name}")
                return
                
        # 2. Reuse current tab if empty and untouched
        current_tab = self.get_current_tab()
        if (current_tab and not current_tab.file_path 
                and not current_tab.modified_flag 
                and current_tab.text.get("1.0", "end-1c") == ""):
            current_tab.load_file(path)
            self.update_tab_title(current_tab)
            self.update_window_title(current_tab)
            self.set_status_message(f"Archivo abierto: {path}")
        else:
            # Create a brand new tab
            self.new_tab(file_path=path)

    def save_current_file(self):
        """Saves active tab's text content."""
        tab = self.get_current_tab()
        if tab:
            return self.save_tab(tab)
        return False

    def save_current_file_as(self):
        """Forces dialog prompt to save active tab under a new name."""
        tab = self.get_current_tab()
        if tab:
            return self.save_tab_as(tab)
        return False

    def save_tab(self, tab):
        """Performs actual file save for a tab, prompting if path is empty."""
        if tab.file_path:
            try:
                tab.save_file(tab.file_path)
                self.set_status_message(f"Guardado: {tab.file_path}")
                return True
            except Exception as e:
                messagebox.showerror("Error de guardado", f"No se pudo escribir en el archivo:\n{e}", parent=self)
                return False
        else:
            return self.save_tab_as(tab)

    def save_tab_as(self, tab):
        """Triggers dialog prompt to write text contents to a path."""
        file_path = filedialog.asksaveasfilename(
            parent=self,
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Markdown", "*.md"), ("Scripts Python", "*.py"), ("Todos los archivos", "*.*")]
        )
        if file_path:
            try:
                tab.save_file(file_path)
                self.set_status_message(f"Guardado como: {file_path}")
                return True
            except Exception as e:
                messagebox.showerror("Error de guardado", f"No se pudo guardar el archivo:\n{e}", parent=self)
                return False
        return False

    def exit_app(self):
        """Exits the application after double-checking every single unsaved tab."""
        # We need a list of tabs to close because self.close_tab_at modifies the tabs list
        tab_ids = list(self.notebook.tabs())
        for tab_id in tab_ids:
            # Verify if this tab still exists (it might have been closed inside the loop)
            if tab_id in self.notebook.tabs():
                tab = self.notebook.nametowidget(tab_id)
                if tab.modified_flag:
                    self.notebook.select(tab)
                    ans = messagebox.askyesnocancel(
                        "Guardar cambios al salir",
                        f"El archivo '{tab.file_name}' ha sido modificado.\n¿Deseas guardar los cambios antes de salir?",
                        parent=self
                    )
                    if ans is True: # Save
                        saved = self.save_tab(tab)
                        if not saved:
                            return # Cancel exit
                    elif ans is None: # Cancel
                        return # Cancel exit
                        
        self.destroy()

    # Edit operations
    def undo_action(self):
        tab = self.get_current_tab()
        if tab:
            try:
                tab.text.edit_undo()
                tab.update_line_numbers()
            except tk.TclError:
                pass # Nothing to undo

    def redo_action(self):
        tab = self.get_current_tab()
        if tab:
            try:
                tab.text.edit_redo()
                tab.update_line_numbers()
            except tk.TclError:
                pass # Nothing to redo

    def cut_action(self):
        tab = self.get_current_tab()
        if tab:
            tab.text.event_generate("<<Cut>>")
            tab.update_line_numbers()

    def copy_action(self):
        tab = self.get_current_tab()
        if tab:
            tab.text.event_generate("<<Copy>>")

    def paste_action(self):
        tab = self.get_current_tab()
        if tab:
            tab.text.event_generate("<<Paste>>")
            tab.update_line_numbers()

    def select_all_action(self):
        tab = self.get_current_tab()
        if tab:
            tab.text.tag_add("sel", "1.0", "end")
            tab.text.mark_set("insert", "end")
            return "break" # prevent default Tkinter behavior if any

    # Search & Replace Panel Actions
    def show_find_panel(self):
        """Shows the Find & Replace panel and sets focus to the input box."""
        self.find_panel.pack(before=self.notebook, side="top", fill="x")
        self.find_entry.focus_set()
        # Prepopulate entry with currently highlighted text
        tab = self.get_current_tab()
        if tab:
            try:
                sel_text = tab.text.get(tk.SEL_FIRST, tk.SEL_LAST)
                if sel_text and "\n" not in sel_text:
                    self.find_entry.delete(0, tk.END)
                    self.find_entry.insert(0, sel_text)
            except tk.TclError:
                pass

    def hide_find_panel(self):
        """Hides the panel and clears selection tags."""
        self.find_panel.pack_forget()
        tab = self.get_current_tab()
        if tab:
            tab.text.focus_set()

    def find_next(self):
        """Finds next occurrence of text matching find_entry query in active tab."""
        tab = self.get_current_tab()
        if not tab:
            return
        query = self.find_entry.get()
        if not query:
            return
            
        start_pos = tab.text.index(tk.INSERT)
        
        # Perform search from current cursor index forward
        idx = tab.text.search(query, start_pos, stopindex=tk.END, nocase=True)
        
        # Wrap search around from 1.0 if not found
        if not idx:
            idx = tab.text.search(query, "1.0", stopindex=start_pos, nocase=True)
            
        if idx:
            end_idx = f"{idx} + {len(query)}c"
            tab.text.tag_remove("sel", "1.0", tk.END)
            tab.text.tag_add("sel", idx, end_idx)
            tab.text.mark_set(tk.INSERT, end_idx)
            tab.text.see(idx)
            tab.text.focus_set()
            self.set_status_message(f"Coincidencia encontrada en posición: {idx}")
        else:
            self.set_status_message("No se encontraron coincidencias.")

    def replace_text(self):
        """Replaces current search selection match and finds next."""
        tab = self.get_current_tab()
        if not tab:
            return
        query = self.find_entry.get()
        replace_val = self.replace_entry.get()
        if not query:
            return
            
        try:
            sel_start = tab.text.index(tk.SEL_FIRST)
            sel_end = tab.text.index(tk.SEL_LAST)
            selected_text = tab.text.get(sel_start, sel_end)
            
            if selected_text.lower() == query.lower():
                tab.text.delete(sel_start, sel_end)
                tab.text.insert(sel_start, replace_val)
                # Keep new text highlighted
                new_end = f"{sel_start} + {len(replace_val)}c"
                tab.text.tag_add("sel", sel_start, new_end)
                tab.text.mark_set(tk.INSERT, new_end)
                tab.update_line_numbers()
                self.set_status_message("Texto reemplazado.")
        except tk.TclError:
            pass # No text selected or mismatched selection
            
        self.find_next()

    def replace_all_text(self):
        """Replaces all matches of the search query in the active tab."""
        tab = self.get_current_tab()
        if not tab:
            return
        query = self.find_entry.get()
        replace_val = self.replace_entry.get()
        if not query:
            return
            
        tab.text.edit_separator()
        
        start = "1.0"
        count = 0
        while True:
            pos = tab.text.search(query, start, stopindex=tk.END, nocase=True)
            if not pos:
                break
            end_pos = f"{pos} + {len(query)}c"
            tab.text.delete(pos, end_pos)
            tab.text.insert(pos, replace_val)
            start = f"{pos} + {len(replace_val)}c"
            count += 1
            
        tab.text.edit_separator()
        tab.update_line_numbers()
        
        if count > 0:
            messagebox.showinfo("Reemplazar todo", f"Se realizaron {count} reemplazos.", parent=self)
            self.set_status_message(f"Reemplazos completados: {count} cambios.")
        else:
            self.set_status_message("No se encontraron coincidencias para reemplazar.")

    # View options toggles
    def toggle_line_numbers(self):
        """Show or hide line number canvas globally on all tabs."""
        self.line_numbers = self.line_nums_var.get()
        
        for tab_id in self.notebook.tabs():
            tab = self.notebook.nametowidget(tab_id)
            if self.line_numbers:
                tab.line_canvas.grid(row=0, column=0, sticky="ns", padx=(0, 2))
                tab.update_line_numbers()
            else:
                tab.line_canvas.grid_remove()

    def toggle_word_wrap(self):
        """Enable or disable word wrapping globally on all tabs."""
        self.word_wrap = self.word_wrap_var.get()
        
        for tab_id in self.notebook.tabs():
            tab = self.notebook.nametowidget(tab_id)
            tab.set_word_wrap(self.word_wrap)

    def zoom_tabs(self, factor):
        """Triggers zoom on all open tabs (increases, decreases, or resets font size)."""
        for tab_id in self.notebook.tabs():
            tab = self.notebook.nametowidget(tab_id)
            tab.zoom(factor)
        self.set_status_message(f"Zoom ajustado (factor: {factor if factor != 0 else 'Restablecido'}).")

    def toggle_theme(self):
        """Switches the theme dynamically between light and dark."""
        next_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme(next_theme)
        self.set_status_message(f"Tema cambiado a {next_theme.capitalize()}.")

    # Help About
    def show_about_dialog(self):
        """Displays a clean dialog info panel about Mousepad Clone."""
        messagebox.showinfo(
            "Acerca de Mousepad",
            "Mousepad Note Editor v1.0\n\n"
            "Un editor de notas rápido, moderno y ligero para escritorio, "
            "desarrollado con Python y Tkinter.\n\n"
            "Creado por Antigravity.",
            parent=self
        )

    # Status Bar helpers
    def set_status_message(self, message):
        """Changes the left-hand text display in the status bar."""
        self.status_message.configure(text=message)

    def update_status_cursor(self, line, col):
        """Updates the cursor coordinates (Line, Column) in the status bar."""
        self.status_cursor.configure(text=f"Lín {line}, Col {col} | UTF-8")

if __name__ == "__main__":
    app = MousepadApp()
    app.mainloop()
