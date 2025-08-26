

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import pandas as pd
import numpy as np
import json
import os
from typing import Dict, List, Optional, Any
import threading
from license_manager import LicenseManager, LicenseManagerUI



class PlottingApplication:
    """
    Main application class for the comprehensive plotting tool.
    
    Features:
    - Interactive GUI with comprehensive menu system
    - Multiple chart types (line, scatter, bar, histogram)
    - Data import/export capabilities
    - Customizable plot settings
    - Save/load project functionality
    """
    
    def __init__(self):
        """Initialize the main application."""
        self.root = tk.Tk()
        self.root.title("Plotting Application v1.0")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Application state
        self.current_file = None
        self.data = pd.DataFrame()
        self.plot_history = []
        self.current_plot_index = -1
        self.unsaved_changes = False
        
        # Plot settings
        self.plot_settings = {
            'chart_type': 'line',
            'title': 'Plot Title',
            'xlabel': 'X-axis',
            'ylabel': 'Y-axis',
            'color': 'blue',
            'grid': True,
            'legend': True,
            'line_style': '-',
            'marker_style': 'o',
            'alpha': 1.0
        }
        
                # license manager object
        self.license = LicenseManager()

        # 🔐 Ask for license before opening the rest of the app
        if not self.license.active:
            self.ask_for_license()

        self._setup_ui()
        self._setup_bindings()
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
    def _setup_ui(self):
        """Set up the user interface components."""
        # Create menu bar
        self._create_menu_bar()
        
        # Create toolbar
        self._create_toolbar()
        
        # Create main layout
        self._create_main_layout()
        
        # Create status bar
        self._create_status_bar()
        
    def _create_menu_bar(self):
        """Create the application menu bar."""
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)
        
        # File menu
        file_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_project, accelerator="Ctrl+N")
        file_menu.add_command(label="Open...", command=self.open_project, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="Save", command=self.save_project, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self.save_project_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Import Data...", command=self.import_data)
        file_menu.add_command(label="Export Plot...", command=self.export_plot)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_closing, accelerator="Ctrl+Q")
        
        # Edit menu
        edit_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=self.cut_data, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy_data, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste_data, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Clear Data", command=self.clear_data)
        edit_menu.add_command(label="Select All", command=self.select_all, accelerator="Ctrl+A")
        
        # View menu
        view_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Zoom In", command=self.zoom_in, accelerator="Ctrl+a")
        view_menu.add_command(label="Zoom Out", command=self.zoom_out, accelerator="Ctrl+-")
        view_menu.add_command(label="Reset View", command=self.reset_view, accelerator="Ctrl+0")
        view_menu.add_separator()
        view_menu.add_checkbutton(label="Grid", command=self.toggle_grid, accelerator="Ctrl+G")
        view_menu.add_checkbutton(label="Legend", command=self.toggle_legend, accelerator="Ctrl+L")
        view_menu.add_separator()
        view_menu.add_command(label="Refresh Plot", command=self.refresh_plot, accelerator="F5")
        
        # Tools menu
        tools_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Plot Settings...", command=self.open_plot_settings)
        tools_menu.add_command(label="Data Editor...", command=self.open_data_editor)
        tools_menu.add_separator()
        tools_menu.add_command(label="Generate Sample Data", command=self.generate_sample_data)
        tools_menu.add_command(label="Statistics", command=self.show_statistics)
        tools_menu.add_separator()
        tools_menu.add_command(label="License Manager...", command=self.open_license_manager)        
        tools_menu.add_command(label="Preferences...", command=self.open_preferences)
        
        # Help menu
        help_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation", command=self.show_documentation)
        help_menu.add_command(label="Keyboard Shortcuts", command=self.show_shortcuts)
        help_menu.add_separator()
        help_menu.add_command(label="About", command=self.show_about)
    
    def _create_toolbar(self):
        """Create the application toolbar."""
        self.toolbar = ttk.Frame(self.root)
        self.toolbar.pack(side=tk.TOP, fill=tk.X, padx=2, pady=2)
        
        # File operations
        ttk.Button(self.toolbar, text="📁", command=self.open_project, 
                  width=3).pack(side=tk.LEFT, padx=1)
        ttk.Button(self.toolbar, text="💾", command=self.save_project, 
                  width=3).pack(side=tk.LEFT, padx=1)
        
        ttk.Separator(self.toolbar, orient='vertical').pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Chart types
        ttk.Label(self.toolbar, text="Chart:").pack(side=tk.LEFT, padx=(5,2))
        self.chart_type_var = tk.StringVar(value="line")
        chart_combo = ttk.Combobox(self.toolbar, textvariable=self.chart_type_var, 
                                  values=["line", "scatter", "bar", "histogram"],
                                  width=10, state="readonly")
        chart_combo.pack(side=tk.LEFT, padx=2)
        chart_combo.bind("<<ComboboxSelected>>", self._on_chart_type_change)
        
        ttk.Separator(self.toolbar, orient='vertical').pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Quick actions
        ttk.Button(self.toolbar, text="📊", command=self.refresh_plot, 
                  width=3).pack(side=tk.LEFT, padx=1)
        ttk.Button(self.toolbar, text="⚙️", command=self.open_plot_settings, 
                  width=3).pack(side=tk.LEFT, padx=1)
        ttk.Button(self.toolbar, text="📈", command=self.show_statistics, 
                  width=3).pack(side=tk.LEFT, padx=1)
    
    def _create_main_layout(self):
        """Create the main application layout."""
        # Create paned window for resizable layout
        self.main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel for data and controls
        self.left_frame = ttk.Frame(self.main_paned, width=300)
        self.main_paned.add(self.left_frame, weight=1)
        
        # Right panel for plotting
        self.right_frame = ttk.Frame(self.main_paned)
        self.main_paned.add(self.right_frame, weight=3)
        
        self._create_left_panel()
        self._create_right_panel()
    
    def _create_left_panel(self):
        """Create the left panel with data controls."""
        # Data section
        data_frame = ttk.LabelFrame(self.left_frame, text="Data", padding=5)
        data_frame.pack(fill=tk.BOTH, expand=True, pady=(0,5))
        
        # Data entry buttons
        button_frame = ttk.Frame(data_frame)
        button_frame.pack(fill=tk.X, pady=(0,5))
        
        ttk.Button(button_frame, text="Import Data", 
                  command=self.import_data).pack(side=tk.LEFT, padx=(0,2))
        ttk.Button(button_frame, text="Manual Entry", 
                  command=self.open_data_editor).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Sample Data", 
                  command=self.generate_sample_data).pack(side=tk.LEFT, padx=2)
        
        # Data preview
        self.data_tree = ttk.Treeview(data_frame, height=10)
        scrollbar_y = ttk.Scrollbar(data_frame, orient=tk.VERTICAL, command=self.data_tree.yview)
        scrollbar_x = ttk.Scrollbar(data_frame, orient=tk.HORIZONTAL, command=self.data_tree.xview)
        self.data_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.data_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Plot controls section
        controls_frame = ttk.LabelFrame(self.left_frame, text="Plot Controls", padding=5)
        controls_frame.pack(fill=tk.X, pady=5)
        
        # X and Y axis selection
        ttk.Label(controls_frame, text="X-axis:").pack(anchor=tk.W)
        self.x_var = tk.StringVar()
        self.x_combo = ttk.Combobox(controls_frame, textvariable=self.x_var, 
                                   state="readonly", width=25)
        self.x_combo.pack(fill=tk.X, pady=(0,5))
        
        ttk.Label(controls_frame, text="Y-axis:").pack(anchor=tk.W)
        self.y_var = tk.StringVar()
        self.y_combo = ttk.Combobox(controls_frame, textvariable=self.y_var, 
                                   state="readonly", width=25)
        self.y_combo.pack(fill=tk.X, pady=(0,5))
        
        # Plot button
        ttk.Button(controls_frame, text="Generate Plot", 
                  command=self.generate_plot).pack(fill=tk.X, pady=5)
    
    def _create_right_panel(self):
        """Create the right panel with matplotlib canvas."""
        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        
        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.fig, self.right_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Create navigation toolbar
        self.toolbar_nav = NavigationToolbar2Tk(self.canvas, self.right_frame)
        self.toolbar_nav.update()
        
        # Initial empty plot
        self._create_empty_plot()
    
    def _create_status_bar(self):
        """Create the status bar."""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_label = ttk.Label(self.status_bar, text="Ready")
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        self.progress_bar = ttk.Progressbar(self.status_bar, length=200)
        self.progress_bar.pack(side=tk.RIGHT, padx=5, pady=2)
    
    def _setup_bindings(self):
        """Set up keyboard bindings."""
        self.root.bind('<Control-n>', lambda e: self.new_project())
        self.root.bind('<Control-o>', lambda e: self.open_project())
        self.root.bind('<Control-s>', lambda e: self.save_project())
        self.root.bind('<Control-Shift-S>', lambda e: self.save_project_as())
        self.root.bind('<Control-q>', lambda e: self._on_closing())
        self.root.bind('<Control-z>', lambda e: self.undo())
        self.root.bind('<Control-y>', lambda e: self.redo())
        self.root.bind('<F5>', lambda e: self.refresh_plot())
        self.root.bind('<Control-g>', lambda e: self.toggle_grid())
        self.root.bind('<Control-l>', lambda e: self.toggle_legend())
    
    def _create_empty_plot(self):
        """Create an empty plot with welcome message."""
        self.ax.clear()
        self.ax.text(0.5, 0.5, 'Welcome to Plotting Application\n\nImport data or generate sample data to begin',
                    ha='center', va='center', transform=self.ax.transAxes,
                    fontsize=14, alpha=0.7)
        self.ax.set_title('Ready to Plot')
        self.canvas.draw()
    
    def _update_status(self, message: str):
        """Update the status bar message."""
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    def _update_data_tree(self):
        """Update the data tree view with current data."""
        # Clear existing items
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)
        
        if self.data.empty:
            return
        
        # Set up columns
        self.data_tree["columns"] = list(self.data.columns)
        self.data_tree["show"] = "tree headings"
        
        # Configure column headings
        self.data_tree.heading("#0", text="Index", anchor=tk.W)
        for col in self.data.columns:
            self.data_tree.heading(col, text=col, anchor=tk.W)
            self.data_tree.column(col, width=80)
        
        # Add data rows (limit to 100 for performance)
        for i, (index, row) in enumerate(self.data.head(100).iterrows()):
            values = [str(row[col]) for col in self.data.columns]
            self.data_tree.insert("", "end", text=str(index), values=values)
        
        # Update column combos
        columns = [""] + list(self.data.columns)
        self.x_combo["values"] = columns
        self.y_combo["values"] = columns
        
        if len(self.data.columns) >= 2:
            self.x_var.set(self.data.columns[0])
            self.y_var.set(self.data.columns[1])
    
    def _on_chart_type_change(self, event=None):
        """Handle chart type change."""
        self.plot_settings['chart_type'] = self.chart_type_var.get()
        if not self.data.empty:
            self.generate_plot()
    
    # File operations
    def new_project(self):
        """Create a new project."""
        if self.unsaved_changes:
            result = messagebox.askyesnocancel("New Project", 
                                             "Save current project before creating new one?")
            if result is True:
                self.save_project()
            elif result is None:
                return
        
        self.current_file = None
        self.data = pd.DataFrame()
        self.plot_history = []
        self.current_plot_index = -1
        self.unsaved_changes = False
        
        self._update_data_tree()
        self._create_empty_plot()
        self._update_status("New project created")
    
    def open_project(self):
        """Open an existing project."""
        filename = filedialog.askopenfilename(
            title="Open Project",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r') as f:
                    project_data = json.load(f)
                
                self.data = pd.DataFrame(project_data.get('data', {}))
                self.plot_settings = project_data.get('plot_settings', self.plot_settings)
                self.current_file = filename
                self.unsaved_changes = False
                
                self._update_data_tree()
                self.chart_type_var.set(self.plot_settings['chart_type'])
                self._update_status(f"Opened: {os.path.basename(filename)}")
                
                if not self.data.empty:
                    self.generate_plot()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open project: {str(e)}")
    
    def save_project(self):
        """Save the current project."""
        if self.current_file:
            self._save_project_to_file(self.current_file)
        else:
            self.save_project_as()
    
    def save_project_as(self):
        """Save the current project with a new name."""
        filename = filedialog.asksaveasfilename(
            title="Save Project As",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            self._save_project_to_file(filename)
            self.current_file = filename
    
    def _save_project_to_file(self, filename: str):
        """Save project data to file."""
        try:
            project_data = {
                'data': self.data.to_dict() if not self.data.empty else {},
                'plot_settings': self.plot_settings
            }
            
            with open(filename, 'w') as f:
                json.dump(project_data, f, indent=2)
            
            self.unsaved_changes = False
            self._update_status(f"Saved: {os.path.basename(filename)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save project: {str(e)}")
    
    def import_data(self):
        """Import data from CSV or Excel file."""
        filename = filedialog.askopenfilename(
            title="Import Data",
            filetypes=[
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            try:
                if filename.endswith(('.xlsx', '.xls')):
                    self.data = pd.read_excel(filename)
                else:
                    self.data = pd.read_csv(filename)
                
                self._update_data_tree()
                self.unsaved_changes = True
                self._update_status(f"Imported: {os.path.basename(filename)}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import data: {str(e)}")
    
    def export_plot(self):
        """Export the current plot to file."""
        if self.ax.has_data():
            filename = filedialog.asksaveasfilename(
                title="Export Plot",
                defaultextension=".png",
                filetypes=[
                    ("PNG files", "*.png"),
                    ("PDF files", "*.pdf"),
                    ("SVG files", "*.svg"),
                    ("All files", "*.*")
                ]
            )
            
            if filename:
                try:
                    self.fig.savefig(filename, dpi=300, bbox_inches='tight')
                    self._update_status(f"Exported: {os.path.basename(filename)}")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to export plot: {str(e)}")
        else:
            messagebox.showwarning("Warning", "No plot to export")
    
    # Edit operations
    def undo(self):
        """Undo last operation."""
        # Placeholder for undo functionality
        messagebox.showinfo("Info", "Undo functionality not implemented yet")
    
    def redo(self):
        """Redo last undone operation."""
        # Placeholder for redo functionality
        messagebox.showinfo("Info", "Redo functionality not implemented yet")
    
    def cut_data(self):
        """Cut selected data."""
        # Placeholder for cut functionality
        messagebox.showinfo("Info", "Cut functionality not implemented yet")
    
    def copy_data(self):
        """Copy selected data."""
        # Placeholder for copy functionality
        messagebox.showinfo("Info", "Copy functionality not implemented yet")
    
    def paste_data(self):
        """Paste data from clipboard."""
        # Placeholder for paste functionality
        messagebox.showinfo("Info", "Paste functionality not implemented yet")
    
    def clear_data(self):
        """Clear all data."""
        result = messagebox.askyesno("Clear Data", "Are you sure you want to clear all data?")
        if result:
            self.data = pd.DataFrame()
            self._update_data_tree()
            self._create_empty_plot()
            self.unsaved_changes = True
            self._update_status("Data cleared")
    
    def select_all(self):
        """Select all data."""
        # Placeholder for select all functionality
        messagebox.showinfo("Info", "Select all functionality not implemented yet")
    
    # View operations
    def zoom_in(self):
        """Zoom in on the plot."""
        if hasattr(self.toolbar_nav, 'zoom'):
            self.toolbar_nav.zoom()
    
    def zoom_out(self):
        """Zoom out of the plot."""
        if hasattr(self.toolbar_nav, 'zoom'):
            self.toolbar_nav.zoom()
    
    def reset_view(self):
        """Reset the plot view."""
        if hasattr(self.toolbar_nav, 'home'):
            self.toolbar_nav.home()
    
    def toggle_grid(self):
        """Toggle grid display."""
        self.plot_settings['grid'] = not self.plot_settings['grid']
        self.ax.grid(self.plot_settings['grid'])
        self.canvas.draw()
    
    def toggle_legend(self):
        """Toggle legend display."""
        self.plot_settings['legend'] = not self.plot_settings['legend']
        if not self.data.empty:
            self.generate_plot()
    
    def refresh_plot(self):
        """Refresh the current plot."""
        if not self.data.empty:
            self.generate_plot()
        self._update_status("Plot refreshed")
    
    # Tools operations
    def open_plot_settings(self):
        """Open plot settings dialog."""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Plot Settings")
        settings_window.geometry("400x500")
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Create settings form
        frame = ttk.Frame(settings_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(frame, text="Title:").pack(anchor=tk.W)
        title_var = tk.StringVar(value=self.plot_settings['title'])
        ttk.Entry(frame, textvariable=title_var).pack(fill=tk.X, pady=(0,10))
        
        # X-axis label
        ttk.Label(frame, text="X-axis Label:").pack(anchor=tk.W)
        xlabel_var = tk.StringVar(value=self.plot_settings['xlabel'])
        ttk.Entry(frame, textvariable=xlabel_var).pack(fill=tk.X, pady=(0,10))
        
        # Y-axis label
        ttk.Label(frame, text="Y-axis Label:").pack(anchor=tk.W)
        ylabel_var = tk.StringVar(value=self.plot_settings['ylabel'])
        ttk.Entry(frame, textvariable=ylabel_var).pack(fill=tk.X, pady=(0,10))
        
        # Color
        ttk.Label(frame, text="Color:").pack(anchor=tk.W)
        color_var = tk.StringVar(value=self.plot_settings['color'])
        color_combo = ttk.Combobox(frame, textvariable=color_var,
                                  values=["blue", "red", "green", "orange", "purple", "brown", "pink"],
                                  state="readonly")
        color_combo.pack(fill=tk.X, pady=(0,10))
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def apply_settings():
            self.plot_settings['title'] = title_var.get()
            self.plot_settings['xlabel'] = xlabel_var.get()
            self.plot_settings['ylabel'] = ylabel_var.get()
            self.plot_settings['color'] = color_var.get()
            self.generate_plot()
            settings_window.destroy()
        
        ttk.Button(button_frame, text="Apply", command=apply_settings).pack(side=tk.RIGHT, padx=(5,0))
        ttk.Button(button_frame, text="Cancel", command=settings_window.destroy).pack(side=tk.RIGHT)
    
    def open_data_editor(self):
        """Open data editor dialog."""
        editor_window = tk.Toplevel(self.root)
        editor_window.title("Data Editor")
        editor_window.geometry("600x400")
        editor_window.transient(self.root)
        
        # Create simple data entry form
        frame = ttk.Frame(editor_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Enter data (comma-separated values, one row per line):").pack(anchor=tk.W)
        
        text_widget = tk.Text(frame, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Example data
        if not self.data.empty:
            text_widget.insert(tk.END, self.data.to_csv(index=False))
        else:
            text_widget.insert(tk.END, "x,y\n1,2\n2,4\n3,6\n4,8\n5,10")
        
        button_frame = ttk.Frame(editor_window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def apply_data():
            try:
                from io import StringIO
                data_text = text_widget.get("1.0", tk.END).strip()
                self.data = pd.read_csv(StringIO(data_text))
                self._update_data_tree()
                self.unsaved_changes = True
                editor_window.destroy()
                self._update_status("Data updated")
            except Exception as e:
                messagebox.showerror("Error", f"Invalid data format: {str(e)}")
        
        ttk.Button(button_frame, text="Apply", command=apply_data).pack(side=tk.RIGHT, padx=(5,0))
        ttk.Button(button_frame, text="Cancel", command=editor_window.destroy).pack(side=tk.RIGHT)
    
    def generate_sample_data(self):
        """Generate sample data for testing."""
        # Create sample data
        np.random.seed(42)
        x = np.linspace(0, 10, 50)
        y1 = np.sin(x) + np.random.normal(0, 0.1, len(x))
        y2 = np.cos(x) + np.random.normal(0, 0.1, len(x))
        y3 = x * 0.5 + np.random.normal(0, 0.5, len(x))
        
        self.data = pd.DataFrame({
            'X': x,
            'Sin': y1,
            'Cos': y2,
            'Linear': y3
        })
        
        self._update_data_tree()
        self.unsaved_changes = True
        self._update_status("Sample data generated")
    
    def show_statistics(self):
        """Show data statistics."""
        if self.data.empty:
            messagebox.showwarning("Warning", "No data available for statistics")
            return
        
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Data Statistics")
        stats_window.geometry("500x400")
        
        frame = ttk.Frame(stats_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Create text widget for statistics
        text_widget = tk.Text(frame, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Generate statistics
        stats_text = "DATA STATISTICS\n" + "="*50 + "\n\n"
        stats_text += "Basic Information:\n"
        stats_text += f"Rows: {len(self.data)}\n"
        stats_text += f"Columns: {len(self.data.columns)}\n\n"
        
        stats_text += "Descriptive Statistics:\n"
        stats_text += str(self.data.describe()) + "\n\n"
        
        stats_text += "Data Types:\n"
        stats_text += str(self.data.dtypes) + "\n\n"
        
        stats_text += "Missing Values:\n"
        stats_text += str(self.data.isnull().sum()) + "\n"
        
        text_widget.insert(tk.END, stats_text)
        text_widget.config(state=tk.DISABLED)
    
    def open_preferences(self):
        """Open application preferences."""
        messagebox.showinfo("Info", "Preferences dialog not implemented yet")
    
    # Plot generation
    def generate_plot(self):
        """Generate the plot based on current settings and data."""
        if self.data.empty:
            messagebox.showwarning("Warning", "No data available for plotting")
            return
        
        x_col = self.x_var.get()
        y_col = self.y_var.get()
        
        if not x_col or not y_col:
            messagebox.showwarning("Warning", "Please select X and Y columns")
            return
        
        try:
            self.ax.clear()
            
            chart_type = self.plot_settings['chart_type']
            color = self.plot_settings['color']
            
            if chart_type == 'line':
                self.ax.plot(self.data[x_col], self.data[y_col], 
                           color=color, marker='o', linewidth=2, markersize=4)
            elif chart_type == 'scatter':
                self.ax.scatter(self.data[x_col], self.data[y_col], 
                              color=color, alpha=0.7, s=50)
            elif chart_type == 'bar':
                self.ax.bar(self.data[x_col], self.data[y_col], color=color, alpha=0.8)
            elif chart_type == 'histogram':
                self.ax.hist(self.data[y_col], bins=20, color=color, alpha=0.7, edgecolor='black')
            
            # Apply settings
            self.ax.set_title(self.plot_settings['title'], fontsize=14, fontweight='bold')
            self.ax.set_xlabel(self.plot_settings['xlabel'], fontsize=12)
            self.ax.set_ylabel(self.plot_settings['ylabel'], fontsize=12)
            self.ax.grid(self.plot_settings['grid'], alpha=0.3)
            
            if self.plot_settings['legend'] and chart_type != 'histogram':
                self.ax.legend([y_col])
            
            # Improve layout
            self.fig.tight_layout()
            self.canvas.draw()
            
            self._update_status(f"Generated {chart_type} plot")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate plot: {str(e)}")
    
    # Help operations
    def show_documentation(self):
        """Show application documentation."""
        doc_window = tk.Toplevel(self.root)
        doc_window.title("Documentation")
        doc_window.geometry("600x500")
        
        frame = ttk.Frame(doc_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = tk.Text(frame, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        doc_text = """COMPREHENSIVE PLOTTING APPLICATION DOCUMENTATION

OVERVIEW:
This application provides a full-featured plotting interface for data visualization.

FEATURES:
• Import data from CSV and Excel files
• Generate various chart types (line, scatter, bar, histogram)
• Customize plot appearance and settings
• Export plots in multiple formats
• Interactive data editing and manipulation
• Statistical analysis of data

GETTING STARTED:
1. Import data using File → Import Data or generate sample data
2. Select X and Y columns from the dropdowns
3. Choose chart type from the toolbar
4. Click "Generate Plot" to create visualization
5. Use Tools → Plot Settings to customize appearance

KEYBOARD SHORTCUTS:
• Ctrl+N: New project
• Ctrl+O: Open project
• Ctrl+S: Save project
• Ctrl+Shift+S: Save as
• Ctrl+Z: Undo
• Ctrl+Y: Redo
• F5: Refresh plot
• Ctrl+G: Toggle grid
• Ctrl+L: Toggle legend

CHART TYPES:
• Line: Connected data points with lines
• Scatter: Individual data points
• Bar: Vertical bars for categorical data
• Histogram: Frequency distribution

DATA FORMATS:
Supported file formats include:
• CSV files (.csv)
• Excel files (.xlsx, .xls)
• Manual data entry through Data Editor

EXPORT FORMATS:
• PNG (high resolution)
• PDF (vector format)
• SVG (scalable vector graphics)

For additional help, contact support or visit our website.
"""
        
        text_widget.insert(tk.END, doc_text)
        text_widget.config(state=tk.DISABLED)
    
    def show_shortcuts(self):
        """Show keyboard shortcuts."""
        shortcuts = {
            "File Operations": [
                ("Ctrl+N", "New project"),
                ("Ctrl+O", "Open project"),
                ("Ctrl+S", "Save project"),
                ("Ctrl+Shift+S", "Save as"),
                ("Ctrl+Q", "Exit")
            ],
            "Edit Operations": [
                ("Ctrl+Z", "Undo"),
                ("Ctrl+Y", "Redo"),
                ("Ctrl+X", "Cut"),
                ("Ctrl+C", "Copy"),
                ("Ctrl+V", "Paste")
            ],
            "View Operations": [
                ("F5", "Refresh plot"),
                ("Ctrl+G", "Toggle grid"),
                ("Ctrl+L", "Toggle legend"),
                ("Ctrl++", "Zoom in"),
                ("Ctrl+-", "Zoom out"),
                ("Ctrl+0", "Reset view")
            ]
        }
        
        shortcuts_window = tk.Toplevel(self.root)
        shortcuts_window.title("Keyboard Shortcuts")
        shortcuts_window.geometry("400x500")
        
        frame = ttk.Frame(shortcuts_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        for category, shortcut_list in shortcuts.items():
            ttk.Label(frame, text=category, font=('TkDefaultFont', 10, 'bold')).pack(anchor=tk.W, pady=(10,5))
            
            for shortcut, description in shortcut_list:
                shortcut_frame = ttk.Frame(frame)
                shortcut_frame.pack(fill=tk.X, pady=1)
                
                ttk.Label(shortcut_frame, text=shortcut, font=('TkFixedFont', 9)).pack(side=tk.LEFT, padx=(20,10))
                ttk.Label(shortcut_frame, text=description).pack(side=tk.LEFT)
    
    def show_about(self):
        """Show about dialog."""
        about_text = """Comprehensive Plotting Application
Version 1.0.0

A full-featured GUI plotting tool built with Python, tkinter, and matplotlib.

Features:
• Interactive data visualization
• Multiple chart types
• Data import/export
• Customizable plot settings
• Statistical analysis

Built with:
• Python 3.x
• tkinter (GUI framework)
• matplotlib (plotting)
• pandas (data handling)
• numpy (numerical operations)

© 2024 Plotting Application
"""
        messagebox.showinfo("About", about_text)

    def ask_for_license(self):
        while True:
            key = tk.simpledialog.askstring("License Required", "Enter your license key:")
            if key and self.license.activate(key):
                messagebox.showinfo("License", "License activated successfully.")
                break
            else:
                messagebox.showerror("License", "Invalid license key. Try again.")


    def open_license_manager(self):
        LicenseManagerUI(self.root, self.license)

    def _on_closing(self):
        """Handle application closing."""
        if self.unsaved_changes:
            result = messagebox.askyesnocancel("Exit Application", 
                                             "Save current project before exiting?")
            if result is True:
                self.save_project()
            elif result is None:
                return
        
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Start the application."""
        self.root.mainloop()


def main():
    """Main function to run the application."""
    app = PlottingApplication()
    app.run()


if __name__ == "__main__":
    main()