# PDF Literature Renamer

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A Python script to automatically rename PDF files in your literature collection to follow a consistent "Year-Title" format. The script extracts metadata and content from PDF files to determine the publication year and title, then renames them accordingly.

## 🎯 Why Use This Tool?

- **Organize Literature Collections**: Transform messy filenames into clean, consistent formats
- **Academic Research**: Perfect for managing research papers and academic publications  
- **Chronological Sorting**: Files are automatically organized by publication year
- **Batch Processing**: Handle hundreds of PDFs at once
- **Safe Preview**: Dry-run mode lets you see changes before applying them

## Features

- **Intelligent PDF Analysis**: Extracts titles and years from PDF metadata and content
- **Smart Title Cleaning**: Sanitizes filenames by removing special characters and formatting consistently
- **Multiple Year Detection Methods**: Uses metadata, copyright dates, and content patterns
- **Conflict Resolution**: Automatically handles naming conflicts with numeric suffixes
- **Dry-run Mode**: Preview changes before applying them
- **Comprehensive Logging**: Detailed logs saved to `pdf_rename.log`
- **Error Handling**: Gracefully handles corrupted or unreadable PDFs

## Installation

1. **Clone or download** this repository to your desired location
2. **Navigate** to the project directory
3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   ```
4. **Activate the virtual environment**:
   - Windows: `.venv\Scripts\activate`
   - macOS/Linux: `source .venv/bin/activate`
5. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

```bash
# Preview what files would be renamed (recommended first step)
python Rename.py --dry-run

# Actually rename files in current directory
python Rename.py

# Specify a folder containing PDFs
python Rename.py "C:\My\PDF\Folder"

# Or use the --directory flag
python Rename.py --directory "C:\My\PDF\Folder"
```

### Advanced Options

```bash
# Process files in a specific directory with preview
python Rename.py "/path/to/your/pdfs" --dry-run

# Process files recursively (including subdirectories)
python Rename.py --directory "/path/to/pdfs" --recursive

# Enable verbose logging for debugging
python Rename.py --verbose --dry-run

# Combine multiple options
python Rename.py "C:\Research\Papers" --recursive --verbose --dry-run
```

### Command Line Arguments

- `directory` (positional): Directory containing PDF files (default: current directory)
- `--directory`, `-d`: Alternative way to specify directory
- `--dry-run`, `-n`: Show what would be renamed without actually renaming files
- `--recursive`, `-r`: Process PDF files in subdirectories as well
- `--verbose`, `-v`: Enable verbose output for detailed debugging
- `--help`, `-h`: Show help message with usage examples

## Example Output

### Before Renaming:
```
Assortment under sequencial  .pdf
Choice driven dial a ride.pdf
DiscreteChoiceWithLatentClass.pdf
Naval Research Logistics - 2019 - Chen - Assortment optimization.pdf
```

### After Renaming:
```
2018-Assortment-optimization-under-the-Sequential-Multinomial-Logit-Model.pdf
2022-Choice-driven-dial-a-ride-problem-for-demand-responsive-mobility-service.pdf
2003-PII-0167-81169500002-J.pdf
2020-Assortment-optimization-with-position-effects-under-the-nested-logit-model.pdf
```

## How It Works

1. **PDF Analysis**: The script opens each PDF file and attempts to extract:
   - Title from PDF metadata (`/Title` field)
   - Creation/modification dates from metadata
   - Text content from the first few pages

2. **Year Extraction**: Uses multiple patterns to find publication years:
   - Copyright notices (`© 2023`)
   - Publication statements (`Published in 2023`)
   - Years in parentheses `(2023)`
   - Simple 4-digit year patterns

3. **Title Extraction**: Looks for titles in:
   - PDF metadata title field
   - First meaningful lines of text content
   - Filters out headers, page numbers, and other non-title content

4. **Filename Generation**: 
   - Cleans titles by removing special characters
   - Replaces spaces with hyphens
   - Creates format: `YYYY-Clean-Title.pdf`
   - Handles naming conflicts automatically

## File Organization

After running the script, your PDFs will be organized chronologically and with descriptive names:

```
2003-PII-0167-81169500002-J.pdf
2007-Order-Effects-in-Stated-Choice-Experiments.pdf
2014-Examining-the-Impact-of-Ranking-on-Consumer-Behavior.pdf
2015-Assortment-optimization-under-a-multinomial-logit-model.pdf
...
2025-Integrated-Fleet-and-Demand-Control-for-On-Demand-Platforms.pdf
```

## Logging

The script creates detailed logs in `pdf_rename.log` including:
- Processing status for each file
- Extracted metadata (title, year)
- Success/failure notifications
- Error messages for problematic files

## Error Handling

The script handles various edge cases:
- **Corrupted PDFs**: Skips unreadable files and logs errors
- **Missing Metadata**: Falls back to content analysis and filename parsing
- **Naming Conflicts**: Adds numeric suffixes (e.g., `title_2.pdf`)
- **Special Characters**: Automatically sanitizes filenames for filesystem compatibility
- **Long Titles**: Truncates excessively long filenames

## Troubleshooting

### Common Issues

1. **"PyPDF2 is required" Error**:
   ```bash
   pip install PyPDF2
   ```

2. **Permission Errors**: Ensure you have write permissions in the target directory

3. **Files Not Renamed**: Check the log file for specific error messages

4. **Incorrect Years/Titles**: Some PDFs may have poor metadata or unusual formatting

### Backup Recommendation

Before running on important files, consider:
1. Making a backup copy of your PDF directory
2. Running with `--dry-run` first to preview changes
3. Testing on a small subset of files initially

## Requirements

- Python 3.7+
- PyPDF2 library
- python-dateutil library

## Contributing

If you encounter issues or have suggestions for improvements:

1. Check the log file for detailed error information
2. Test with `--dry-run` to isolate issues
3. Consider the PDF quality and metadata availability
4. Open an issue on GitHub with:
   - Your operating system
   - Python version
   - Sample PDF that causes issues (if possible)
   - Complete error message

### Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/pdf-literature-renamer.git
cd pdf-literature-renamer

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
python Rename.py --help
```

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [PyPDF2](https://pypdf2.readthedocs.io/) for PDF processing
- Inspired by the need for organized academic literature collections
- Thanks to all contributors who help improve this tool

---

**Note**: This script works best with academic papers and publications that have proper metadata. Some PDFs (especially older or poorly formatted ones) may not rename perfectly and might require manual adjustment.