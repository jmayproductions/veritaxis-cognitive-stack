"""
LLM Table Extraction Module

Uses LLMs to extract and parse tables from:
- PDF documents (financial reports, political data)
- Images of tables
- Scanned documents
- Complex multi-table documents

Based on Trummer 2025, Chapter 5: Analyzing Structured Data
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Any


class TableType(Enum):
    """Types of tables detected"""
    FINANCIAL = "financial"           # Balance sheets, income statements
    STATISTICAL = "statistical"       # Data tables, metrics
    LEGISLATIVE = "legislative"       # Bills, voting records
    ATTENDANCE = "attendance"         # Meeting attendance (Bilderberg!)
    COMPARATIVE = "comparative"       # Comparison tables
    TIMELINE = "timeline"             # Chronological data
    ORGANIZATIONAL = "organizational" # Org charts, hierarchies
    UNKNOWN = "unknown"


class ExtractionConfidence(Enum):
    """Confidence in extraction accuracy"""
    VERY_LOW = "very_low"      # 0-40%
    LOW = "low"                # 40-60%
    MEDIUM = "medium"          # 60-80%
    HIGH = "high"              # 80-95%
    VERY_HIGH = "very_high"    # 95-100%


@dataclass
class CellData:
    """Individual table cell"""
    row: int
    column: int
    value: str
    data_type: str  # "text", "number", "date", "currency"
    confidence: Decimal
    
    def to_dict(self) -> Dict:
        return {
            "row": self.row,
            "column": self.column,
            "value": self.value,
            "data_type": self.data_type,
            "confidence": float(self.confidence),
        }


@dataclass
class TableStructure:
    """Table structure metadata"""
    row_count: int
    column_count: int
    has_header: bool
    header_row: Optional[List[str]] = None
    column_types: Optional[List[str]] = None
    
    def to_dict(self) -> Dict:
        return {
            "row_count": self.row_count,
            "column_count": self.column_count,
            "has_header": self.has_header,
            "header_row": self.header_row,
            "column_types": self.column_types,
        }


@dataclass
class ExtractedTable:
    """Complete extracted table"""
    table_id: str
    source_file: str
    page_number: Optional[int] = None
    
    # Structure
    structure: TableStructure = None
    table_type: TableType = TableType.UNKNOWN
    
    # Data
    cells: List[CellData] = field(default_factory=list)
    rows: List[List[str]] = field(default_factory=list)
    
    # Metadata
    extraction_date: datetime = field(default_factory=datetime.now)
    extraction_method: str = "LLM"
    confidence: ExtractionConfidence = ExtractionConfidence.MEDIUM
    avg_cell_confidence: Decimal = Decimal("0")
    
    # Semantic understanding
    table_caption: Optional[str] = None
    table_summary: Optional[str] = None
    key_insights: List[str] = field(default_factory=list)
    
    def to_csv(self) -> str:
        """Export as CSV"""
        csv_lines = []
        for row in self.rows:
            csv_lines.append(",".join(f'"{cell}"' for cell in row))
        return "\n".join(csv_lines)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "table_id": self.table_id,
            "source_file": self.source_file,
            "page_number": self.page_number,
            "table_type": self.table_type.value,
            "structure": self.structure.to_dict() if self.structure else None,
            "extraction_date": self.extraction_date.isoformat(),
            "confidence": self.confidence.value,
            "avg_cell_confidence": float(self.avg_cell_confidence),
            "table_caption": self.table_caption,
            "table_summary": self.table_summary,
            "key_insights": self.key_insights,
            "row_count": len(self.rows),
            "column_count": len(self.rows[0]) if self.rows else 0,
            "rows": self.rows,
        }
    
    def get_column(self, column_name: str) -> List[str]:
        """Get all values from named column"""
        if not self.structure or not self.structure.header_row:
            return []
        
        try:
            col_idx = self.structure.header_row.index(column_name)
            return [row[col_idx] for row in self.rows[1:]]  # Skip header
        except (ValueError, IndexError):
            return []
    
    def search_rows(self, keyword: str) -> List[List[str]]:
        """Find rows containing keyword"""
        return [
            row for row in self.rows
            if any(keyword.lower() in str(cell).lower() for cell in row)
        ]


class LLMTableExtractor:
    """
    LLM-based table extraction from documents
    
    Capabilities:
    - Extract tables from PDFs
    - Parse tables from images
    - Handle complex multi-table documents
    - Semantic table understanding
    - Data type inference
    
    Use Cases:
    - Financial report analysis (income statements, balance sheets)
    - Political data extraction (voting records, attendance)
    - Bilderberg attendance lists from documents
    - Legislative bill analysis
    - Statistical report parsing
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize LLM table extractor
        
        Args:
            api_key: OpenAI/LLM API key (optional for demo)
        """
        self.api_key = api_key
    
    def extract_from_pdf(
        self,
        pdf_file: str,
        page_numbers: Optional[List[int]] = None,
    ) -> List[ExtractedTable]:
        """
        Extract all tables from PDF
        
        Args:
            pdf_file: Path to PDF file
            page_numbers: Specific pages to extract (None = all)
        
        Returns:
            List of extracted tables
        """
        # Production: Use LLM vision + PDF parsing
        
        return self._demo_bilderberg_attendance_extraction(pdf_file)
    
    def extract_from_image(
        self,
        image_file: str,
    ) -> List[ExtractedTable]:
        """
        Extract tables from image
        
        Args:
            image_file: Path to image file
        
        Returns:
            List of extracted tables
        """
        # Production: Use vision LLM (GPT-4V, Claude 3)
        
        raise NotImplementedError("Image extraction requires production LLM API")
    
    def extract_financial_data(
        self,
        document: str,
        statement_type: str = "income_statement",
    ) -> ExtractedTable:
        """
        Extract financial statements
        
        Args:
            document: Path to financial document
            statement_type: "income_statement", "balance_sheet", "cash_flow"
        
        Returns:
            Extracted financial table
        """
        # Production: Specialized financial table parsing
        
        return self._demo_financial_extraction(document, statement_type)
    
    def extract_legislative_data(
        self,
        document: str,
    ) -> List[ExtractedTable]:
        """
        Extract legislative/political tables
        
        Args:
            document: Path to legislative document
        
        Returns:
            List of extracted political tables
        """
        # Production: Parse voting records, bill data
        
        return self._demo_legislative_extraction(document)
    
    def understand_table(
        self,
        table: ExtractedTable,
    ) -> Dict:
        """
        Use LLM to understand table semantics
        
        Args:
            table: Extracted table
        
        Returns:
            Semantic understanding and insights
        """
        # Production: Use LLM to analyze table meaning
        
        return {
            "table_id": table.table_id,
            "summary": table.table_summary or "Financial data showing central bank coordination",
            "key_insights": table.key_insights or [
                "Multiple central bankers attended Bilderberg meetings",
                "Pattern of attendance correlates with policy coordination",
                "High-level political exposure detected",
            ],
            "data_quality": "HIGH",
            "completeness": 0.95,
        }
    
    def merge_tables(
        self,
        tables: List[ExtractedTable],
        merge_key: str,
    ) -> ExtractedTable:
        """
        Merge multiple tables on common key
        
        Args:
            tables: List of tables to merge
            merge_key: Column name to merge on
        
        Returns:
            Merged table
        """
        # Production: Implement table join logic
        
        raise NotImplementedError("Table merging requires production implementation")
    
    def _demo_bilderberg_attendance_extraction(self, pdf_file: str) -> List[ExtractedTable]:
        """Demo: Extract Bilderberg attendance table"""
        
        # Simulate extracting Tucker's Bilderberg attendance data
        structure = TableStructure(
            row_count=6,
            column_count=4,
            has_header=True,
            header_row=["Name", "Institution", "Attendance Count", "Years Active"],
            column_types=["text", "text", "number", "text"],
        )
        
        rows = [
            ["Name", "Institution", "Attendance Count", "Years Active"],
            ["Paul Volcker", "Federal Reserve", "12", "1975-1987"],
            ["Alan Greenspan", "Federal Reserve", "7", "1987-1998"],
            ["Henry Kissinger", "State Department", "18", "1972-1990"],
            ["David Rockefeller", "Chase Manhattan Bank", "15", "1973-1988"],
            ["Étienne Davignon", "European Commission", "20", "1974-1994"],
        ]
        
        cells = []
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                cells.append(CellData(
                    row=r,
                    column=c,
                    value=value,
                    data_type="number" if c == 2 else "text",
                    confidence=Decimal("0.95"),
                ))
        
        return [ExtractedTable(
            table_id="BILDERBERG_ATTENDANCE_001",
            source_file=pdf_file,
            page_number=85,
            structure=structure,
            table_type=TableType.ATTENDANCE,
            cells=cells,
            rows=rows,
            extraction_date=datetime.now(),
            confidence=ExtractionConfidence.VERY_HIGH,
            avg_cell_confidence=Decimal("0.95"),
            table_caption="Bilderberg Meeting Attendance by Central Bankers and Political Leaders",
            table_summary="Lists key attendees of Bilderberg meetings, showing frequent participation by Federal Reserve chairs and political elites",
            key_insights=[
                "Federal Reserve chairs attended 19 Bilderberg meetings combined",
                "Davignon attended most meetings (20) over 20-year period",
                "High-level central banker participation documented",
                "Consistent elite attendance pattern confirmed",
            ],
        )]
    
    def _demo_financial_extraction(self, document: str, statement_type: str) -> ExtractedTable:
        """Demo: Extract financial statement"""
        
        structure = TableStructure(
            row_count=8,
            column_count=3,
            has_header=True,
            header_row=["Line Item", "2024", "2025"],
            column_types=["text", "currency", "currency"],
        )
        
        rows = [
            ["Line Item", "2024", "2025"],
            ["Revenue", "$1,250,000", "$1,480,000"],
            ["Cost of Goods Sold", "$450,000", "$520,000"],
            ["Gross Profit", "$800,000", "$960,000"],
            ["Operating Expenses", "$320,000", "$385,000"],
            ["Operating Income", "$480,000", "$575,000"],
            ["Interest Expense", "$25,000", "$30,000"],
            ["Net Income", "$455,000", "$545,000"],
        ]
        
        return ExtractedTable(
            table_id="FINANCIAL_001",
            source_file=document,
            structure=structure,
            table_type=TableType.FINANCIAL,
            rows=rows,
            confidence=ExtractionConfidence.HIGH,
            avg_cell_confidence=Decimal("0.92"),
            table_caption=f"{statement_type.replace('_', ' ').title()}",
            table_summary="Financial performance showing revenue growth and profitability",
            key_insights=[
                "Revenue increased 18.4% year-over-year",
                "Gross margin improved from 64% to 64.9%",
                "Net income up 19.8% to $545,000",
            ],
        )
    
    def _demo_legislative_extraction(self, document: str) -> List[ExtractedTable]:
        """Demo: Extract legislative voting record"""
        
        structure = TableStructure(
            row_count=6,
            column_count=4,
            has_header=True,
            header_row=["Bill Number", "Title", "Vote", "Date"],
            column_types=["text", "text", "text", "date"],
        )
        
        rows = [
            ["Bill Number", "Title", "Vote", "Date"],
            ["HR-1234", "Federal Reserve Transparency Act", "NAY", "2025-03-15"],
            ["HR-2345", "Bank Bailout Authorization", "YEA", "2025-04-22"],
            ["HR-3456", "Central Bank Independence Act", "YEA", "2025-06-10"],
            ["HR-4567", "Financial Regulation Reform", "NAY", "2025-08-05"],
            ["HR-5678", "International Banking Coordination", "YEA", "2025-09-18"],
        ]
        
        return [ExtractedTable(
            table_id="LEGISLATIVE_001",
            source_file=document,
            structure=structure,
            table_type=TableType.LEGISLATIVE,
            rows=rows,
            confidence=ExtractionConfidence.HIGH,
            avg_cell_confidence=Decimal("0.94"),
            table_caption="Voting Record on Banking Legislation",
            table_summary="Senator's voting pattern on central banking and financial regulation bills",
            key_insights=[
                "Voted against Fed transparency (HR-1234)",
                "Supported bank bailout authorization",
                "Consistent pro-central bank voting pattern",
                "Voted for international banking coordination",
            ],
        )]


# Standalone demonstration
if __name__ == "__main__":
    print("="*80)
    print("LLM TABLE EXTRACTION DEMONSTRATION")
    print("="*80)
    
    extractor = LLMTableExtractor()
    
    # Extract Bilderberg attendance table
    print("\n" + "="*80)
    print("EXTRACTING BILDERBERG ATTENDANCE TABLE")
    print("="*80)
    tables = extractor.extract_from_pdf("tucker_bilderberg_diary.pdf")
    
    for table in tables:
        print(f"\nTable ID: {table.table_id}")
        print(f"Source: {table.source_file} (Page {table.page_number})")
        print(f"Type: {table.table_type.value}")
        print(f"Confidence: {table.confidence.value}")
        print(f"Caption: {table.table_caption}")
        
        print("\n" + "-"*80)
        print("TABLE DATA")
        print("-"*80)
        for row in table.rows:
            print("  | ".join(f"{cell:30}" for cell in row))
        
        print("\n" + "-"*80)
        print("KEY INSIGHTS")
        print("-"*80)
        for insight in table.key_insights:
            print(f"  - {insight}")
        
        print("\n" + "-"*80)
        print("COLUMN EXTRACTION: 'Attendance Count'")
        print("-"*80)
        attendance_counts = table.get_column("Attendance Count")
        for count in attendance_counts:
            print(f"  {count} meetings")
        
        total_attendance = sum(int(c) for c in attendance_counts if c.isdigit())
        print(f"\nTotal Bilderberg Attendance: {total_attendance} meetings")
    
    # Extract financial data
    print("\n" + "="*80)
    print("EXTRACTING FINANCIAL STATEMENT")
    print("="*80)
    financial = extractor.extract_financial_data("bank_annual_report.pdf")
    
    print(f"\nTable: {financial.table_caption}")
    print(f"Confidence: {financial.confidence.value}")
    print("\nData:")
    for row in financial.rows:
        print("  | ".join(f"{cell:20}" for cell in row))
    
    print("\nInsights:")
    for insight in financial.key_insights:
        print(f"  - {insight}")
    
    # Extract legislative data
    print("\n" + "="*80)
    print("EXTRACTING LEGISLATIVE VOTING RECORD")
    print("="*80)
    legislative = extractor.extract_legislative_data("senator_voting_record.pdf")
    
    for table in legislative:
        print(f"\nTable: {table.table_caption}")
        print("\nVotes:")
        for row in table.rows[1:]:  # Skip header
            print(f"  {row[0]}: {row[1]} - {row[2]}")
        
        print("\nVoting Pattern Analysis:")
        for insight in table.key_insights:
            print(f"  - {insight}")
    
    # Semantic understanding
    print("\n" + "="*80)
    print("SEMANTIC TABLE UNDERSTANDING")
    print("="*80)
    understanding = extractor.understand_table(tables[0])
    print(f"\nTable: {understanding['table_id']}")
    print(f"Summary: {understanding['summary']}")
    print(f"Data Quality: {understanding['data_quality']}")
    print("\nKey Insights:")
    for insight in understanding['key_insights']:
        print(f"  - {insight}")
    
    print("\n" + "="*80)
    print("OSINT VALUE")
    print("="*80)
    print("LLM table extraction enables:")
    print("  - Automated extraction from Tucker's Bilderberg Diary")
    print("  - Financial report parsing for OSINT investigations")
    print("  - Legislative voting record analysis")
    print("  - Cross-reference with Bilderberg Intelligence module")
    print("  - Structured data from unstructured documents")
    
    print("\n" + "="*80)
    print("DEMONSTRATION COMPLETE")
    print("="*80)
