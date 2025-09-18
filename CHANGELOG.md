# Changelog

All notable changes to the PDF Literature Renamer project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-09-18

### Added
- Initial release of PDF Literature Renamer
- PDF metadata extraction from title fields and content
- Intelligent year detection from multiple sources (metadata, content patterns, copyright)
- Automatic filename sanitization for filesystem compatibility
- Dry-run mode for previewing changes before applying
- Recursive directory processing option
- Verbose logging with detailed debugging information
- Command-line interface with multiple options
- Conflict resolution with automatic suffix addition
- Cross-platform compatibility (Windows, macOS, Linux)
- Comprehensive error handling and logging
- Setup script for easy installation

### Features
- Extract publication year from PDF metadata and content
- Clean and format titles for consistent naming
- Support for custom directory specification
- Recursive subdirectory processing
- Detailed logging to files
- Preview mode (dry-run) before actual renaming
- Automatic handling of naming conflicts
- Support for various PDF formats and metadata standards

## [Future Releases]

### Planned Features
- GUI interface for non-technical users
- Batch processing with progress bars
- Custom naming templates
- Integration with academic databases for metadata
- Backup and restore functionality
- Multi-language support
- Plugin system for custom processors