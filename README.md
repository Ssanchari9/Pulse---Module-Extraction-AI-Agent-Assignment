# Pulse - Module Extraction AI Agent

An AI-powered Streamlit application that extracts structured information from documentation websites, identifying key modules and submodules with detailed descriptions.

## Features

- Extract modules and submodules from documentation websites
- Generate structured JSON output
- Interactive web interface with Streamlit
- Recursive crawling of documentation pages
- Clean and meaningful content extraction
- Export results as JSON

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd pulse_module_extractor
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the Streamlit application:
   ```bash
   streamlit run src/app.py
   ```

2. Open your web browser and navigate to `http://localhost:8501`

3. Enter the documentation URL you want to analyze and click "Extract Modules"

4. View the extracted structure in the web interface or download as JSON

## How It Works

1. **URL Processing**: The application takes a documentation URL as input
2. **Web Crawling**: It recursively crawls the documentation pages
3. **Content Extraction**: Extracts meaningful content from each page
4. **Structure Identification**: Identifies modules and submodules based on page structure
5. **Description Generation**: Creates meaningful descriptions using NLP techniques
6. **Output**: Presents the structured data in an interactive web interface

## Output Format

The application generates a structured JSON output with the following format:

```json
[
  {
    "name": "Module Name",
    "description": "Module description",
    "url": "https://example.com/module",
    "submodules": [
      {
        "name": "Submodule Name",
        "description": "Submodule description",
        "url": "https://example.com/module/submodule"
      }
    ]
  }
]
```

## Limitations

- Works best with well-structured documentation websites
- May not handle JavaScript-rendered content without additional configuration
- Rate limiting or anti-scraping measures on some sites may affect results

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
