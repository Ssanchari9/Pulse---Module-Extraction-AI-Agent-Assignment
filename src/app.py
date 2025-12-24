import streamlit as st
from typing import List, Dict, Optional
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from pathlib import Path
import json
import re
from tqdm import tqdm
import nltk
from nltk.tokenize import sent_tokenize
from nltk.corpus import stopwords

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

# Define data models
class Submodule(BaseModel):
    name: str
    description: str
    url: str

class Module(BaseModel):
    name: str
    description: str
    url: str
    submodules: List[Submodule] = []

class DocumentationExtractor:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.domain = f"{urlparse(base_url).scheme}://{urlparse(base_url).netloc}"
        self.visited_urls = set()
        self.modules: Dict[str, Module] = {}
        
    def is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and belongs to the same domain."""
        parsed = urlparse(url)
        return bool(parsed.netloc) and parsed.netloc == urlparse(self.base_url).netloc
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text."""
        # Remove extra whitespace and newlines
        text = ' '.join(text.split())
        # Remove special characters except basic punctuation
        text = re.sub(r'[^\w\s.,;:!?\-]', ' ', text)
        return text.strip()
    
    def extract_meaningful_text(self, soup: BeautifulSoup) -> str:
        """Extract meaningful content from the page."""
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
            
        # Get text
        text = soup.get_text(separator=' ', strip=True)
        return self.clean_text(text)
    
    def extract_key_phrases(self, text: str, max_phrases: int = 5) -> List[str]:
        """Extract key phrases from text using simple frequency analysis."""
        stop_words = set(stopwords.words('english'))
        words = [word.lower() for word in text.split() if word.isalnum() and word.lower() not in stop_words]
        word_freq = {}
        
        for word in words:
            if word not in word_freq:
                word_freq[word] = 0
            word_freq[word] += 1
            
        # Sort by frequency and get top phrases
        sorted_phrases = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [phrase[0] for phrase in sorted_phrases[:max_phrases]]
    
    def process_page(self, url: str, parent_module: Optional[Module] = None):
        """Process a single documentation page."""
        if url in self.visited_urls:
            return
            
        self.visited_urls.add(url)
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Extract main content
            content = self.extract_meaningful_text(soup)
            
            # Extract title or heading
            title = soup.find('h1')
            title_text = title.get_text(strip=True) if title else Path(urlparse(url).path).stem.replace('-', ' ').title()
            
            # Extract key phrases for description
            key_phrases = self.extract_key_phrases(content)
            description = f"This section covers: {', '.join(key_phrases)}"
            
            # Create module or submodule
            if parent_module is None:
                # This is a top-level module
                module = Module(
                    name=title_text,
                    description=description,
                    url=url
                )
                self.modules[title_text] = module
                current_module = module
            else:
                # This is a submodule
                submodule = Submodule(
                    name=title_text,
                    description=description,
                    url=url
                )
                parent_module.submodules.append(submodule)
                current_module = parent_module
            
            # Find and process links
            for link in soup.find_all('a', href=True):
                next_url = urljoin(self.base_url, link['href'])
                if self.is_valid_url(next_url) and next_url not in self.visited_urls:
                    self.process_page(next_url, current_module)
                    
        except Exception as e:
            st.warning(f"Error processing {url}: {str(e)}")
    
    def extract_structure(self) -> List[dict]:
        """Start the extraction process."""
        self.process_page(self.base_url)
        return [module.dict() for module in self.modules.values()]

def main():
    st.set_page_config(
        page_title="Pulse - Module Extraction AI Agent",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 Pulse - Module Extraction AI Agent")
    st.write("Extract structured information from documentation websites")
    
    # Input URL
    st.sidebar.header("Configuration")
    url = st.sidebar.text_input("Enter documentation URL:", "https://help.instagram.com/")
    
    if st.sidebar.button("Extract Modules"):
        if not url:
            st.error("Please enter a valid URL")
            return
            
        with st.spinner("Extracting documentation structure..."):
            extractor = DocumentationExtractor(url)
            structure = extractor.extract_structure()
            
            # Display results
            st.header("Extracted Documentation Structure")
            
            # Show as expandable tree
            for module in structure:
                with st.expander(f"📁 {module['name']}"):
                    st.write(module['description'])
                    st.caption(f"[Source]({module['url']})")
                    
                    if module['submodules']:
                        st.subheader("Submodules")
                        for submodule in module['submodules']:
                            with st.expander(f"📄 {submodule['name']}"):
                                st.write(submodule['description'])
                                st.caption(f"[Source]({submodule['url']})")
            
            # Show raw JSON output
            with st.expander("View Raw JSON"):
                st.json(structure)
            
            # Download button
            st.download_button(
                label="Download as JSON",
                data=json.dumps(structure, indent=2),
                file_name="documentation_structure.json",
                mime="application/json"
            )

if __name__ == "__main__":
    main()
