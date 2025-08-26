# Comprehensive Plotting Application

A full-featured GUI plotting tool built with Python, providing an intuitive interface for data visualization and analysis.

## Features

### Core Functionality
- **Interactive GUI**: Built with tkinter for cross-platform compatibility
- **Multiple Chart Types**: Line plots, scatter plots, bar charts, and histograms
- **Data Import**: Support for CSV and Excel files
- **Interactive Canvas**: Zoom, pan, and navigate plots with matplotlib integration
- **Customizable Settings**: Full control over plot appearance, colors, labels, and styling
- **Export Options**: Save plots in PNG, PDF, and SVG formats

### User Interface
- **Menu System**: Comprehensive menu bar with File, Edit, View, Tools, and Help menus
- **Toolbar**: Quick access to common functions and chart type selection
- **Data Panel**: Interactive data tree view with column selection
- **Plot Controls**: Easy X/Y axis selection and plot generation
- **Status Bar**: Real-time feedback and progress indication

### Advanced Features
- **Project Management**: Save and load complete projects with data and settings
- **Statistical Analysis**: Built-in descriptive statistics and data summary
- **Data Editor**: Manual data entry and editing capabilities
- **Sample Data Generator**: Create test data for demonstration
- **Keyboard Shortcuts**: Full keyboard support for power users
- **Error Handling**: Robust error handling with user-friendly messages

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Required Packages
- matplotlib (3.7.2+) - Plotting and visualization
- pandas (2.0.3+) - Data manipulation and analysis
- numpy (1.24.3+) - Numerical operations
- openpyxl (3.1.2+) - Excel file support

## Usage

### Running the Application
```bash
python plotting_app.py
```

### Getting Started
1. **Import Data**: Use File → Import Data to load CSV or Excel files
2. **Generate Sample Data**: Use Tools → Generate Sample Data for testing
3. **Select Columns**: Choose X and Y axis columns from the dropdowns
4. **Choose Chart Type**: Select from line, scatter, bar, or histogram
5. **Generate Plot**: Click "Generate Plot" to create visualization
6. **Customize**: Use Tools → Plot Settings to modify appearance
7. **Export**: Save plots using File → Export Plot

### Keyboard Shortcuts
- `Ctrl+N`: New project
- `Ctrl+O`: Open project
- `Ctrl+S`: Save project
- `Ctrl+Shift+S`: Save as
- `F5`: Refresh plot
- `Ctrl+G`: Toggle grid
- `Ctrl+L`: Toggle legend
- `Ctrl+Q`: Exit application

## File Formats

### Data Import
- **CSV Files**: Comma-separated values (.csv)
- **Excel Files**: Excel workbooks (.xlsx, .xls)
- **Manual Entry**: Direct data input through built-in editor

### Plot Export
- **PNG**: High-resolution raster images
- **PDF**: Vector format for publications
- **SVG**: Scalable vector graphics for web

## Architecture

### Main Components
- **PlottingApplication**: Main application class managing GUI and state
- **Menu System**: Comprehensive menu structure with full functionality
- **Data Management**: pandas-based data handling and manipulation
- **Plot Engine**: matplotlib integration for high-quality visualizations
- **File I/O**: Project save/load and data import/export systems

### Code Structure
- Clean, modular design with separation of concerns
- Comprehensive error handling and user feedback
- Extensible architecture for adding new chart types
- Professional-grade documentation and comments

## Contributing

### Development Setup
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run the application: `python plotting_app.py`

### Adding Features
- New chart types can be added to the `generate_plot()` method
- Additional file formats can be supported in import/export functions
- UI enhancements can be made by modifying the setup methods

## License

This project is open source and available under the MIT License.

## Support

For questions, issues, or feature requests, please refer to the built-in Help menu or documentation.