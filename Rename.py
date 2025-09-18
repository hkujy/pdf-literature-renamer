#!/usr/bin/env python3
"""
PDF Literature File Renamer

This script renames PDF files in a directory to follow the format: "Year-Title.pdf"
It extracts metadata from PDF files to determine the publication year and title.
"""

import os
import re
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

try:
    import PyPDF2
except ImportError:
    print("Error: PyPDF2 is required. Install it with: pip install PyPDF2")
    sys.exit(1)

# Configure logging
# (Will be reconfigured in PDFRenamer.__init__ to use target directory)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class PDFRenamer:
    def __init__(self, directory: str = None, recursive: bool = False):
        """Initialize the PDF renamer with a target directory."""
        self.directory = Path(directory) if directory else Path.cwd()
        self.recursive = recursive
        self.renamed_count = 0
        self.failed_count = 0
        
        # Setup logging file in the target directory
        log_file = self.directory / 'pdf_rename.log'
        
        # Remove existing handlers to avoid duplicates
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
        
        # Configure logging with file in target directory
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ],
            force=True
        )
        
    def sanitize_filename(self, filename: str) -> str:
        """
        Clean up filename by removing/replacing invalid characters.
        
        Args:
            filename: The original filename to clean
            
        Returns:
            A cleaned filename safe for the filesystem
        """
        # Remove or replace problematic characters
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        filename = re.sub(r'[\[\](){}]', '', filename)
        filename = re.sub(r'[^\w\s-]', ' ', filename)
        
        # Replace multiple spaces with single space
        filename = re.sub(r'\s+', ' ', filename).strip()
        
        # Replace spaces with hyphens for cleaner filenames
        filename = filename.replace(' ', '-')
        
        # Remove multiple consecutive hyphens
        filename = re.sub(r'-+', '-', filename)
        
        # Remove leading/trailing hyphens
        filename = filename.strip('-')
        
        # Ensure filename isn't too long (Windows has 260 char path limit)
        if len(filename) > 200:
            filename = filename[:200]
            
        return filename
    
    def extract_year_from_text(self, text: str) -> Optional[int]:
        """
        Extract publication year from text using various patterns.
        
        Args:
            text: Text to search for year patterns
            
        Returns:
            The extracted year as integer, or None if not found
        """
        current_year = datetime.now().year
        
        # Common year patterns in academic papers
        year_patterns = [
            r'\b(19|20)\d{2}\b',  # Simple 4-digit years
            r'©\s*(19|20)\d{2}',  # Copyright years
            r'Published\s+in\s+(19|20)\d{2}',  # Publication statements
            r'\((19|20)\d{2}\)',  # Years in parentheses
        ]
        
        found_years = []
        for pattern in year_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    year = int(''.join(match))
                else:
                    year = int(match)
                
                # Only accept reasonable publication years
                if 1900 <= year <= current_year:
                    found_years.append(year)
        
        # Return the most recent reasonable year found
        return max(found_years) if found_years else None
    
    def extract_title_from_text(self, text: str) -> Optional[str]:
        """
        Extract title from the beginning of the PDF text.
        
        Args:
            text: Text content of the PDF
            
        Returns:
            The extracted title, or None if not found
        """
        if not text or len(text.strip()) < 10:
            return None
        
        # Split into lines and process the first meaningful lines
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        if not lines:
            return None
        
        # Usually the title is in the first few lines
        # Look for lines that seem like titles (longer, meaningful text)
        potential_titles = []
        
        for i, line in enumerate(lines[:5]):  # Check first 5 lines
            # Skip very short lines, page numbers, headers
            if (len(line) > 20 and 
                not re.match(r'^\d+$', line) and  # Not just a number
                not re.match(r'^Page \d+', line, re.IGNORECASE) and  # Not page header
                not re.match(r'^\w+\s+\d+,?\s+\d{4}', line)):  # Not date line
                potential_titles.append(line)
        
        if potential_titles:
            # Take the first substantial line as title
            title = potential_titles[0]
            
            # Clean up the title
            title = re.sub(r'\s+', ' ', title).strip()
            
            # Remove common prefixes/suffixes
            title = re.sub(r'^(Title|Abstract|Introduction):\s*', '', title, flags=re.IGNORECASE)
            
            return title
        
        return None
    
    def extract_pdf_metadata(self, pdf_path: Path) -> Tuple[Optional[str], Optional[int]]:
        """
        Extract title and year from PDF metadata and content.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Tuple of (title, year) or (None, None) if extraction fails
        """
        title = None
        year = None
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Try to extract from metadata first
                if pdf_reader.metadata:
                    metadata = pdf_reader.metadata
                    
                    # Get title from metadata
                    if metadata.get('/Title'):
                        title = str(metadata['/Title']).strip()
                    
                    # Look for year in creation date or modification date
                    for date_key in ['/CreationDate', '/ModDate']:
                        if metadata.get(date_key):
                            date_str = str(metadata[date_key])
                            year_match = re.search(r'(19|20)\d{2}', date_str)
                            if year_match:
                                potential_year = int(year_match.group())
                                if 1900 <= potential_year <= datetime.now().year:
                                    year = potential_year
                                    break
                
                # If we don't have title or year, extract from content
                if not title or not year:
                    # Extract text from first few pages
                    text_content = ""
                    max_pages = min(3, len(pdf_reader.pages))  # Check first 3 pages
                    
                    for page_num in range(max_pages):
                        try:
                            page = pdf_reader.pages[page_num]
                            text_content += page.extract_text() + "\n"
                        except Exception as e:
                            logging.warning(f"Could not extract text from page {page_num + 1} of {pdf_path}: {e}")
                            continue
                    
                    # Extract title if not found in metadata
                    if not title and text_content:
                        title = self.extract_title_from_text(text_content)
                    
                    # Extract year if not found in metadata
                    if not year and text_content:
                        year = self.extract_year_from_text(text_content)
                
        except Exception as e:
            logging.error(f"Error processing {pdf_path}: {e}")
            return None, None
        
        return title, year
    
    def generate_new_filename(self, title: str, year: int, original_path: Path) -> str:
        """
        Generate the new filename in Year-Title format.
        
        Args:
            title: The extracted title
            year: The extracted year
            original_path: Original file path for fallback
            
        Returns:
            The new filename
        """
        if not title:
            # Use original filename without extension as fallback
            title = original_path.stem
        
        # Clean the title for filename use
        clean_title = self.sanitize_filename(title)
        
        if not year:
            # If no year found, use current year or extract from original filename
            year_match = re.search(r'(19|20)\d{2}', original_path.name)
            if year_match:
                year = int(year_match.group())
            else:
                year = datetime.now().year
        
        # Create the new filename
        new_filename = f"{year}-{clean_title}.pdf"
        
        return new_filename
    
    def rename_pdf_files(self, dry_run: bool = False) -> None:
        """
        Rename all PDF files in the directory.
        
        Args:
            dry_run: If True, only show what would be renamed without actually renaming
        """
        # Get PDF files based on recursive setting
        if self.recursive:
            pdf_files = list(self.directory.rglob("*.pdf"))
        else:
            pdf_files = list(self.directory.glob("*.pdf"))
        
        if not pdf_files:
            logging.info("No PDF files found in the directory.")
            return
        
        logging.info(f"Found {len(pdf_files)} PDF files to process.")
        
        for pdf_file in pdf_files:
            try:
                # Show relative path for better readability
                relative_path = pdf_file.relative_to(self.directory)
                logging.info(f"Processing: {relative_path}")
                
                # Extract metadata
                title, year = self.extract_pdf_metadata(pdf_file)
                
                # Generate new filename
                new_filename = self.generate_new_filename(title, year, pdf_file)
                new_path = pdf_file.parent / new_filename
                
                # Check if file already has the correct name
                if pdf_file.name == new_filename:
                    logging.info(f"  Already correctly named: {new_filename}")
                    continue
                
                # Check for name conflicts
                if new_path.exists() and new_path != pdf_file:
                    counter = 1
                    base_name = new_path.stem
                    while new_path.exists():
                        new_filename = f"{base_name}_{counter}.pdf"
                        new_path = pdf_file.parent / new_filename
                        counter += 1
                    logging.warning(f"  Name conflict resolved: {new_filename}")
                
                if dry_run:
                    logging.info(f"  Would rename to: {new_filename}")
                    logging.debug(f"  Extracted - Title: {title}, Year: {year}")
                else:
                    # Perform the rename
                    pdf_file.rename(new_path)
                    logging.info(f"  Renamed to: {new_filename}")
                    self.renamed_count += 1
                
            except Exception as e:
                logging.error(f"Failed to process {pdf_file.name}: {e}")
                self.failed_count += 1
        
        # Summary
        if dry_run:
            logging.info(f"Dry run completed. {len(pdf_files)} files would be processed.")
        else:
            logging.info(f"Renaming completed. {self.renamed_count} files renamed, {self.failed_count} failed.")

def main():
    """Main function to run the PDF renamer."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Rename PDF files to Year-Title format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python Rename.py --dry-run                           # Preview changes in current directory
  python Rename.py -d "C:/My Papers" --dry-run         # Preview changes in specific directory
  python Rename.py --directory "/path/to/pdfs"         # Rename files in specific directory
  python Rename.py                                     # Rename files in current directory
        """
    )
    
    parser.add_argument("directory", nargs='?', 
                       help="Directory containing PDF files (default: current directory)")
    parser.add_argument("--directory", "-d", dest="alt_directory",
                       help="Alternative way to specify directory containing PDF files")
    parser.add_argument("--dry-run", "-n", action="store_true",
                       help="Show what would be renamed without actually renaming")
    parser.add_argument("--recursive", "-r", action="store_true",
                       help="Process PDF files in subdirectories as well")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Enable verbose output (more detailed logging)")
    
    args = parser.parse_args()
    
    # Determine target directory
    target_directory = args.directory or args.alt_directory or os.getcwd()
    
    # Validate directory exists
    if not os.path.exists(target_directory):
        print(f"Error: Directory '{target_directory}' does not exist.")
        sys.exit(1)
    
    if not os.path.isdir(target_directory):
        print(f"Error: '{target_directory}' is not a directory.")
        sys.exit(1)
    
    # Set logging level based on verbose flag
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Create renamer instance
    renamer = PDFRenamer(target_directory, recursive=args.recursive)
    
    print(f"Processing PDF files in: {renamer.directory.absolute()}")
    if args.recursive:
        print("Recursive mode: Including subdirectories")
    if args.dry_run:
        print("DRY RUN MODE: No files will be actually renamed")
    print("=" * 60)
    
    # Run the renaming process
    try:
        renamer.rename_pdf_files(dry_run=args.dry_run)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        logging.error(f"Unexpected error in main: {e}")
        sys.exit(1)
    
    print("=" * 60)
    if args.dry_run:
        print("Dry run completed. Use without --dry-run to actually rename files.")
    else:
        print("Process completed!")
    print(f"Check '{renamer.directory / 'pdf_rename.log'}' for detailed logs.")

if __name__ == "__main__":
    main()