"""
Selector Engine
===============

Robust data extraction with multiple strategies:
- CSS selectors (BeautifulSoup)
- XPath expressions (lxml)
- Regular expressions
- Fallback extraction chains
- Extraction validation

Based on: Python Web Scraping 2E, Chapter 2
"""

from typing import Optional, List, Dict, Any, Union, Callable
from dataclasses import dataclass, field
from enum import Enum
from bs4 import BeautifulSoup, Tag, NavigableString
import lxml.html
import re
import logging


logger = logging.getLogger(__name__)


class ExtractionStrategy(Enum):
    """Data extraction strategy"""
    CSS = "css_selector"
    XPATH = "xpath"
    REGEX = "regex"
    CUSTOM = "custom_function"
    FALLBACK_CHAIN = "fallback_chain"


class DataType(Enum):
    """Expected data type"""
    TEXT = "text"
    HTML = "html"
    URL = "url"
    NUMBER = "number"
    DATE = "date"
    EMAIL = "email"
    PHONE = "phone"
    LIST = "list"


@dataclass
class ExtractionRule:
    """Rule for extracting data"""
    
    # Extraction method
    strategy: ExtractionStrategy
    selector: str  # CSS selector, XPath, or regex pattern
    
    # Output configuration
    field_name: str
    data_type: DataType = DataType.TEXT
    multiple: bool = False  # Extract multiple values
    
    # Processing
    strip_whitespace: bool = True
    lowercase: bool = False
    
    # Validation
    required: bool = False
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    pattern: Optional[str] = None  # Regex pattern for validation
    
    # Transformation
    transform: Optional[Callable[[str], Any]] = None
    default_value: Any = None
    
    # Fallback
    fallback_selectors: List[str] = field(default_factory=list)


@dataclass
class ExtractedData:
    """Container for extracted data"""
    
    success: bool
    data: Dict[str, Any] = field(default_factory=dict)
    errors: Dict[str, List[str]] = field(default_factory=dict)
    warnings: Dict[str, List[str]] = field(default_factory=dict)
    
    def add_error(self, field: str, message: str):
        """Add extraction error"""
        if field not in self.errors:
            self.errors[field] = []
        self.errors[field].append(message)
        self.success = False
    
    def add_warning(self, field: str, message: str):
        """Add extraction warning"""
        if field not in self.warnings:
            self.warnings[field] = []
        self.warnings[field].append(message)


class SelectorEngine:
    """
    Robust data extraction engine with multiple strategies.
    
    Supports:
    - CSS selectors via BeautifulSoup
    - XPath via lxml
    - Regular expressions
    - Custom extraction functions
    - Fallback chains
    - Data validation and transformation
    
    Example:
        engine = SelectorEngine()
        
        # Define extraction rules
        rules = [
            ExtractionRule(
                strategy=ExtractionStrategy.CSS,
                selector="h1.title",
                field_name="title",
                required=True
            ),
            ExtractionRule(
                strategy=ExtractionStrategy.XPATH,
                selector="//div[@class='content']//p",
                field_name="paragraphs",
                multiple=True
            )
        ]
        
        # Extract from HTML
        html = "<html>...</html>"
        result = engine.extract(html, rules)
        
        if result.success:
            print(result.data)
    """
    
    def __init__(
        self,
        default_parser: str = "lxml",
        strict_mode: bool = False
    ):
        """
        Initialize selector engine.
        
        Args:
            default_parser: Default BeautifulSoup parser
            strict_mode: Fail on validation errors vs warnings
        """
        self.default_parser = default_parser
        self.strict_mode = strict_mode
        
        logger.info(f"SelectorEngine initialized: parser={default_parser}, strict={strict_mode}")
    
    def extract(
        self,
        html: Union[str, bytes],
        rules: List[ExtractionRule],
        url: Optional[str] = None
    ) -> ExtractedData:
        """
        Extract data from HTML using rules.
        
        Args:
            html: HTML content (string or bytes)
            rules: List of extraction rules
            url: Base URL for resolving relative URLs
        
        Returns:
            ExtractedData with extracted fields
        """
        result = ExtractedData(success=True)
        
        # Parse HTML
        soup = BeautifulSoup(html, self.default_parser)
        lxml_tree = lxml.html.fromstring(html if isinstance(html, bytes) else html.encode())
        
        # Apply each rule
        for rule in rules:
            try:
                value = self._extract_field(soup, lxml_tree, rule, url)
                
                # Validate
                validation_error = self._validate_value(value, rule)
                
                if validation_error:
                    if rule.required:
                        result.add_error(rule.field_name, validation_error)
                    else:
                        result.add_warning(rule.field_name, validation_error)
                        
                        # Use default value
                        if rule.default_value is not None:
                            value = rule.default_value
                
                # Transform
                if value is not None and rule.transform:
                    try:
                        value = rule.transform(value)
                    except Exception as e:
                        result.add_warning(
                            rule.field_name,
                            f"Transformation failed: {e}"
                        )
                
                # Store result
                if value is not None:
                    result.data[rule.field_name] = value
                elif rule.default_value is not None:
                    result.data[rule.field_name] = rule.default_value
                
            except Exception as e:
                logger.error(f"Error extracting {rule.field_name}: {e}")
                if rule.required:
                    result.add_error(rule.field_name, str(e))
                else:
                    result.add_warning(rule.field_name, str(e))
        
        return result
    
    def _extract_field(
        self,
        soup: BeautifulSoup,
        lxml_tree: lxml.html.HtmlElement,
        rule: ExtractionRule,
        base_url: Optional[str]
    ) -> Any:
        """Extract single field using specified strategy"""
        
        if rule.strategy == ExtractionStrategy.CSS:
            return self._extract_css(soup, rule, base_url)
        
        elif rule.strategy == ExtractionStrategy.XPATH:
            return self._extract_xpath(lxml_tree, rule, base_url)
        
        elif rule.strategy == ExtractionStrategy.REGEX:
            html_text = str(soup)
            return self._extract_regex(html_text, rule)
        
        elif rule.strategy == ExtractionStrategy.FALLBACK_CHAIN:
            # Try primary selector, then fallbacks
            for selector in [rule.selector] + rule.fallback_selectors:
                try:
                    temp_rule = ExtractionRule(
                        strategy=ExtractionStrategy.CSS,
                        selector=selector,
                        field_name=rule.field_name,
                        data_type=rule.data_type,
                        multiple=rule.multiple
                    )
                    value = self._extract_css(soup, temp_rule, base_url)
                    if value:
                        return value
                except Exception:
                    continue
            
            return None
        
        else:
            raise ValueError(f"Unsupported strategy: {rule.strategy}")
    
    def _extract_css(
        self,
        soup: BeautifulSoup,
        rule: ExtractionRule,
        base_url: Optional[str]
    ) -> Any:
        """Extract using CSS selector"""
        
        if rule.multiple:
            elements = soup.select(rule.selector)
            values = [
                self._process_element(elem, rule, base_url)
                for elem in elements
            ]
            return [v for v in values if v is not None]
        else:
            element = soup.select_one(rule.selector)
            if element:
                return self._process_element(element, rule, base_url)
        
        return None
    
    def _extract_xpath(
        self,
        lxml_tree: lxml.html.HtmlElement,
        rule: ExtractionRule,
        base_url: Optional[str]
    ) -> Any:
        """Extract using XPath"""
        
        elements = lxml_tree.xpath(rule.selector)
        
        if not elements:
            return None
        
        if rule.multiple:
            values = [
                self._process_lxml_element(elem, rule, base_url)
                for elem in elements
            ]
            return [v for v in values if v is not None]
        else:
            return self._process_lxml_element(elements[0], rule, base_url)
    
    def _extract_regex(
        self,
        text: str,
        rule: ExtractionRule
    ) -> Any:
        """Extract using regular expression"""
        
        pattern = re.compile(rule.selector, re.DOTALL | re.IGNORECASE)
        
        if rule.multiple:
            matches = pattern.findall(text)
            return [self._process_text(m, rule) for m in matches]
        else:
            match = pattern.search(text)
            if match:
                # Return first group or full match
                value = match.group(1) if match.groups() else match.group(0)
                return self._process_text(value, rule)
        
        return None
    
    def _process_element(
        self,
        element: Tag,
        rule: ExtractionRule,
        base_url: Optional[str]
    ) -> Any:
        """Process BeautifulSoup element based on data type"""
        
        if rule.data_type == DataType.TEXT:
            text = element.get_text()
            return self._process_text(text, rule)
        
        elif rule.data_type == DataType.HTML:
            return str(element)
        
        elif rule.data_type == DataType.URL:
            # Extract href or src
            url = element.get('href') or element.get('src')
            if url and base_url:
                from urllib.parse import urljoin
                url = urljoin(base_url, url)
            return url
        
        else:
            text = element.get_text()
            return self._convert_type(text, rule)
    
    def _process_lxml_element(
        self,
        element: Union[lxml.html.HtmlElement, str],
        rule: ExtractionRule,
        base_url: Optional[str]
    ) -> Any:
        """Process lxml element based on data type"""
        
        # Handle text results from XPath
        if isinstance(element, str):
            return self._process_text(element, rule)
        
        if rule.data_type == DataType.TEXT:
            text = element.text_content()
            return self._process_text(text, rule)
        
        elif rule.data_type == DataType.HTML:
            return lxml.html.tostring(element, encoding='unicode')
        
        elif rule.data_type == DataType.URL:
            url = element.get('href') or element.get('src')
            if url and base_url:
                from urllib.parse import urljoin
                url = urljoin(base_url, url)
            return url
        
        else:
            text = element.text_content()
            return self._convert_type(text, rule)
    
    def _process_text(self, text: str, rule: ExtractionRule) -> str:
        """Process extracted text"""
        
        if rule.strip_whitespace:
            text = text.strip()
            # Normalize whitespace
            text = ' '.join(text.split())
        
        if rule.lowercase:
            text = text.lower()
        
        return text if text else None
    
    def _convert_type(self, text: str, rule: ExtractionRule) -> Any:
        """Convert text to specified data type"""
        
        if not text:
            return None
        
        text = self._process_text(text, rule)
        
        if rule.data_type == DataType.NUMBER:
            # Extract first number
            match = re.search(r'-?\d+\.?\d*', text)
            if match:
                num_str = match.group()
                return float(num_str) if '.' in num_str else int(num_str)
        
        elif rule.data_type == DataType.EMAIL:
            # Extract email
            match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
            if match:
                return match.group()
        
        elif rule.data_type == DataType.PHONE:
            # Extract phone (simple pattern)
            match = re.search(r'[\d\-\(\)\+\s]{10,}', text)
            if match:
                return match.group().strip()
        
        return text
    
    def _validate_value(self, value: Any, rule: ExtractionRule) -> Optional[str]:
        """
        Validate extracted value.
        
        Returns:
            Error message if validation fails, None otherwise
        """
        # Check required
        if rule.required and value is None:
            return "Required field is missing"
        
        if value is None:
            return None
        
        # For lists, validate each item
        if isinstance(value, list):
            if rule.required and len(value) == 0:
                return "Required field is empty list"
            return None
        
        # Convert to string for validation
        value_str = str(value)
        
        # Check length
        if rule.min_length is not None and len(value_str) < rule.min_length:
            return f"Value too short (min {rule.min_length} chars)"
        
        if rule.max_length is not None and len(value_str) > rule.max_length:
            return f"Value too long (max {rule.max_length} chars)"
        
        # Check pattern
        if rule.pattern:
            if not re.match(rule.pattern, value_str):
                return f"Value does not match required pattern"
        
        return None
    
    def extract_links(
        self,
        html: Union[str, bytes],
        base_url: Optional[str] = None,
        filter_pattern: Optional[str] = None
    ) -> List[str]:
        """
        Extract all links from HTML.
        
        Args:
            html: HTML content
            base_url: Base URL for resolving relative URLs
            filter_pattern: Regex pattern to filter URLs
        
        Returns:
            List of URLs
        """
        soup = BeautifulSoup(html, self.default_parser)
        links = []
        
        for tag in soup.find_all(['a', 'link']):
            href = tag.get('href')
            if href:
                # Resolve relative URLs
                if base_url:
                    from urllib.parse import urljoin
                    href = urljoin(base_url, href)
                
                # Apply filter
                if filter_pattern:
                    if not re.search(filter_pattern, href):
                        continue
                
                links.append(href)
        
        return list(set(links))  # Deduplicate
    
    def extract_metadata(
        self,
        html: Union[str, bytes]
    ) -> Dict[str, Any]:
        """
        Extract common metadata from HTML.
        
        Returns:
            Dict with title, description, keywords, og tags, etc.
        """
        soup = BeautifulSoup(html, self.default_parser)
        metadata = {}
        
        # Title
        title_tag = soup.find('title')
        if title_tag:
            metadata['title'] = title_tag.get_text().strip()
        
        # Meta description
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag:
            metadata['description'] = desc_tag.get('content', '').strip()
        
        # Meta keywords
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        if keywords_tag:
            metadata['keywords'] = keywords_tag.get('content', '').strip()
        
        # Open Graph tags
        og_tags = {}
        for tag in soup.find_all('meta', attrs={'property': re.compile(r'^og:')}):
            prop = tag.get('property')
            content = tag.get('content')
            if prop and content:
                og_tags[prop] = content
        
        if og_tags:
            metadata['open_graph'] = og_tags
        
        # Twitter Card tags
        twitter_tags = {}
        for tag in soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')}):
            name = tag.get('name')
            content = tag.get('content')
            if name and content:
                twitter_tags[name] = content
        
        if twitter_tags:
            metadata['twitter'] = twitter_tags
        
        # Canonical URL
        canonical_tag = soup.find('link', attrs={'rel': 'canonical'})
        if canonical_tag:
            metadata['canonical_url'] = canonical_tag.get('href')
        
        return metadata


# Common extraction rule templates
def create_title_rule(
    selector: str = "h1",
    required: bool = True
) -> ExtractionRule:
    """Create rule for extracting page title"""
    return ExtractionRule(
        strategy=ExtractionStrategy.CSS,
        selector=selector,
        field_name="title",
        required=required,
        min_length=1,
        max_length=500
    )


def create_content_rule(
    selector: str = "article, .content, .main",
    multiple: bool = False
) -> ExtractionRule:
    """Create rule for extracting main content"""
    return ExtractionRule(
        strategy=ExtractionStrategy.CSS,
        selector=selector,
        field_name="content",
        data_type=DataType.TEXT,
        multiple=multiple,
        min_length=10
    )


def create_date_rule(
    selector: str = "time",
    attribute: str = "datetime"
) -> ExtractionRule:
    """Create rule for extracting dates"""
    return ExtractionRule(
        strategy=ExtractionStrategy.CSS,
        selector=selector,
        field_name="date",
        data_type=DataType.DATE
    )


# Example usage
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Example HTML
    html = """
    <html>
        <head>
            <title>Example Page - Test Site</title>
            <meta name="description" content="This is an example page for testing">
        </head>
        <body>
            <h1 class="title">Welcome to Example</h1>
            <div class="content">
                <p>This is the main content.</p>
                <p>It has multiple paragraphs.</p>
            </div>
            <div class="sidebar">
                <a href="/page1">Link 1</a>
                <a href="/page2">Link 2</a>
            </div>
        </body>
    </html>
    """
    
    # Create engine
    engine = SelectorEngine()
    
    # Define extraction rules
    rules = [
        ExtractionRule(
            strategy=ExtractionStrategy.CSS,
            selector="h1.title",
            field_name="heading",
            required=True
        ),
        ExtractionRule(
            strategy=ExtractionStrategy.CSS,
            selector=".content p",
            field_name="paragraphs",
            multiple=True
        ),
        ExtractionRule(
            strategy=ExtractionStrategy.XPATH,
            selector="//div[@class='sidebar']//a/@href",
            field_name="sidebar_links",
            multiple=True,
            data_type=DataType.URL
        )
    ]
    
    # Extract data
    print("=== Extracting Data ===")
    result = engine.extract(html, rules)
    
    if result.success:
        print("\n✓ Extraction successful")
        for field, value in result.data.items():
            print(f"\n{field}:")
            if isinstance(value, list):
                for item in value:
                    print(f"  - {item}")
            else:
                print(f"  {value}")
    else:
        print("\n✗ Extraction failed")
        for field, errors in result.errors.items():
            print(f"\n{field} errors:")
            for error in errors:
                print(f"  - {error}")
    
    # Extract metadata
    print("\n=== Extracting Metadata ===")
    metadata = engine.extract_metadata(html)
    for key, value in metadata.items():
        print(f"{key}: {value}")
    
    # Extract links
    print("\n=== Extracting Links ===")
    links = engine.extract_links(html, base_url="https://example.com")
    for link in links:
        print(f"  - {link}")
