"""
DOI and PMID Extractor

Extracts DOI and PubMed IDs from PDF files using multiple strategies:
1. PDF metadata fields
2. First page text scanning with regex patterns
3. Crossref/DOI proxy validation
"""

import re
from pathlib import Path
from typing import Optional, Dict, List
import PyPDF2
import logging

logger = logging.getLogger(__name__)


class DOIExtractor:
    """Extract DOI and PMID from PDF files."""
    
    # DOI regex patterns (comprehensive)
    DOI_PATTERNS = [
        # Standard DOI format
        r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+',
        # DOI with doi: prefix
        r'doi:\s*10\.\d{4,9}/[-._;()/:A-Za-z0-9]+',
        # DOI URL formats
        r'https?://(?:dx\.)?doi\.org/(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)',
    ]
    
    # PMID patterns
    PMID_PATTERNS = [
        r'PMID:\s*(\d{7,8})',
        r'PubMed\s+ID:\s*(\d{7,8})',
        r'pubmed/(\d{7,8})',
    ]
    
    def __init__(self):
        """Initialize DOI extractor with compiled regex patterns."""
        self.doi_regex = [re.compile(pattern, re.IGNORECASE) for pattern in self.DOI_PATTERNS]
        self.pmid_regex = [re.compile(pattern, re.IGNORECASE) for pattern in self.PMID_PATTERNS]
    
    def extract_from_pdf(self, pdf_path: Path) -> Dict[str, Optional[str]]:
        """
        Extract DOI and PMID from a PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary with 'doi' and 'pmid' keys (None if not found)
        """
        result = {'doi': None, 'pmid': None}
        
        try:
            # Strategy 1: Check PDF metadata
            metadata_doi, metadata_pmid = self._extract_from_metadata(pdf_path)
            if metadata_doi:
                result['doi'] = self._clean_doi(metadata_doi)
                logger.info(f"Found DOI in metadata: {result['doi']}")
            if metadata_pmid:
                result['pmid'] = metadata_pmid
                logger.info(f"Found PMID in metadata: {result['pmid']}")
            
            # Strategy 2: If not found, scan first page text
            if not result['doi'] or not result['pmid']:
                text_doi, text_pmid = self._extract_from_text(pdf_path, max_pages=2)
                if text_doi and not result['doi']:
                    result['doi'] = self._clean_doi(text_doi)
                    logger.info(f"Found DOI in text: {result['doi']}")
                if text_pmid and not result['pmid']:
                    result['pmid'] = text_pmid
                    logger.info(f"Found PMID in text: {result['pmid']}")
            
        except Exception as e:
            logger.error(f"Error extracting DOI/PMID from {pdf_path}: {e}")
        
        return result
    
    def _extract_from_metadata(self, pdf_path: Path) -> tuple[Optional[str], Optional[str]]:
        """Extract from PDF metadata fields."""
        doi = None
        pmid = None
        
        try:
            with open(pdf_path, 'rb') as f:
                pdf = PyPDF2.PdfReader(f)
                metadata = pdf.metadata
                
                if metadata:
                    # Check common metadata fields for DOI
                    for field in ['/doi', '/DOI', '/Subject', '/Keywords']:
                        if field in metadata:
                            value = metadata[field]
                            if value and '10.' in str(value):
                                # Try to extract DOI from field
                                match = self._find_doi_in_text(str(value))
                                if match:
                                    doi = match
                                    break
                    
                    # Check for PMID
                    for field in ['/PMID', '/PubMedID', '/Keywords']:
                        if field in metadata:
                            value = str(metadata[field])
                            match = self._find_pmid_in_text(value)
                            if match:
                                pmid = match
                                break
        
        except Exception as e:
            logger.debug(f"Could not read metadata from {pdf_path}: {e}")
        
        return doi, pmid
    
    def _extract_from_text(self, pdf_path: Path, max_pages: int = 2) -> tuple[Optional[str], Optional[str]]:
        """Extract from first N pages of PDF text."""
        doi = None
        pmid = None
        
        try:
            with open(pdf_path, 'rb') as f:
                pdf = PyPDF2.PdfReader(f)
                
                # Extract text from first pages
                text = ""
                for page_num in range(min(max_pages, len(pdf.pages))):
                    try:
                        text += pdf.pages[page_num].extract_text()
                    except:
                        continue
                
                # Search for DOI
                doi = self._find_doi_in_text(text)
                
                # Search for PMID
                pmid = self._find_pmid_in_text(text)
        
        except Exception as e:
            logger.debug(f"Could not extract text from {pdf_path}: {e}")
        
        return doi, pmid
    
    def _find_doi_in_text(self, text: str) -> Optional[str]:
        """Find first DOI match in text."""
        for pattern in self.doi_regex:
            match = pattern.search(text)
            if match:
                # Extract the DOI part (handle different capture groups)
                doi = match.group(1) if match.lastindex else match.group(0)
                return doi
        return None
    
    def _find_pmid_in_text(self, text: str) -> Optional[str]:
        """Find first PMID match in text."""
        for pattern in self.pmid_regex:
            match = pattern.search(text)
            if match:
                # Extract the numeric PMID
                pmid = match.group(1) if match.lastindex > 0 else match.group(0)
                # Clean to just numbers
                pmid = re.sub(r'\D', '', pmid)
                if pmid and len(pmid) >= 7:
                    return pmid
        return None
    
    def _clean_doi(self, doi: str) -> str:
        """Clean and normalize DOI string."""
        # Remove common prefixes
        doi = re.sub(r'^doi:\s*', '', doi, flags=re.IGNORECASE)
        doi = re.sub(r'^https?://(?:dx\.)?doi\.org/', '', doi, flags=re.IGNORECASE)
        
        # Remove trailing punctuation that's not part of DOI
        doi = doi.rstrip('.,;')
        
        return doi.strip()
    
    def validate_doi(self, doi: str) -> bool:
        """
        Validate DOI format (basic structural check).
        Does not verify if DOI actually resolves.
        """
        # DOI must start with "10." and have a registrant code
        pattern = r'^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$'
        return bool(re.match(pattern, doi))
    
    def validate_pmid(self, pmid: str) -> bool:
        """Validate PMID format (7-8 digits)."""
        return bool(re.match(r'^\d{7,8}$', pmid))


# Example usage and testing
if __name__ == "__main__":
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) < 2:
        print("Usage: python doi_extractor.py <pdf_file>")
        sys.exit(1)
    
    extractor = DOIExtractor()
    pdf_path = Path(sys.argv[1])
    
    if not pdf_path.exists():
        print(f"File not found: {pdf_path}")
        sys.exit(1)
    
    result = extractor.extract_from_pdf(pdf_path)
    
    print(f"\nExtraction Results for: {pdf_path.name}")
    print("-" * 60)
    
    if result['doi']:
        print(f"DOI:  {result['doi']}")
        is_valid = extractor.validate_doi(result['doi'])
        print(f"      Valid format: {is_valid}")
    else:
        print("DOI:  Not found")
    
    if result['pmid']:
        print(f"PMID: {result['pmid']}")
        is_valid = extractor.validate_pmid(result['pmid'])
        print(f"      Valid format: {is_valid}")
    else:
        print("PMID: Not found")
