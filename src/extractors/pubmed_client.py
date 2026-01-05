"""
PubMed API Client

Uses NCBI Entrez utilities (via BioPython) to fetch publication metadata
from PubMed using DOI or PMID. Returns standardized metadata including
MeSH terms for classification.

Free API with rate limits:
- No API key: 3 requests/second
- With API key: 10 requests/second
"""

from typing import Optional, Dict, List
import time
import logging
from Bio import Entrez
from Bio import Medline

logger = logging.getLogger(__name__)


class PubMedClient:
    """Client for PubMed/NCBI Entrez API."""
    
    def __init__(self, email: str, api_key: Optional[str] = None):
        """
        Initialize PubMed client.
        
        Args:
            email: Your email (required by NCBI)
            api_key: Optional NCBI API key for higher rate limits
        """
        Entrez.email = email
        if api_key:
            Entrez.api_key = api_key
        
        # Rate limiting
        self.requests_per_second = 10 if api_key else 3
        self.last_request_time = 0
    
    def _rate_limit(self):
        """Enforce rate limiting."""
        elapsed = time.time() - self.last_request_time
        min_interval = 1.0 / self.requests_per_second
        
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
        
        self.last_request_time = time.time()
    
    def get_metadata_by_pmid(self, pmid: str) -> Optional[Dict]:
        """
        Fetch publication metadata by PMID.
        
        Args:
            pmid: PubMed ID (e.g., "12345678")
            
        Returns:
            Dictionary with metadata or None if not found
        """
        try:
            self._rate_limit()
            
            # Fetch record
            handle = Entrez.efetch(
                db="pubmed",
                id=pmid,
                rettype="medline",
                retmode="text"
            )
            
            records = Medline.parse(handle)
            record = next(records, None)
            handle.close()
            
            if not record:
                logger.warning(f"No record found for PMID: {pmid}")
                return None
            
            return self._parse_medline_record(record)
        
        except Exception as e:
            logger.error(f"Error fetching PMID {pmid}: {e}")
            return None
    
    def get_metadata_by_doi(self, doi: str) -> Optional[Dict]:
        """
        Fetch publication metadata by DOI.
        
        First searches for PMID using DOI, then fetches full record.
        
        Args:
            doi: Digital Object Identifier
            
        Returns:
            Dictionary with metadata or None if not found
        """
        try:
            # Search for PMID using DOI
            pmid = self.doi_to_pmid(doi)
            if not pmid:
                logger.warning(f"Could not find PMID for DOI: {doi}")
                return None
            
            # Fetch full record using PMID
            return self.get_metadata_by_pmid(pmid)
        
        except Exception as e:
            logger.error(f"Error fetching DOI {doi}: {e}")
            return None
    
    def doi_to_pmid(self, doi: str) -> Optional[str]:
        """
        Convert DOI to PMID using PubMed search.
        
        Args:
            doi: Digital Object Identifier
            
        Returns:
            PMID string or None if not found
        """
        try:
            self._rate_limit()
            
            # Search PubMed for DOI
            handle = Entrez.esearch(
                db="pubmed",
                term=f'"{doi}"[DOI]',
                retmax=1
            )
            
            result = Entrez.read(handle)
            handle.close()
            
            id_list = result.get("IdList", [])
            if id_list:
                return id_list[0]
            
            return None
        
        except Exception as e:
            logger.error(f"Error converting DOI to PMID: {e}")
            return None
    
    def _parse_medline_record(self, record: Dict) -> Dict:
        """
        Parse Medline record into standardized metadata format.
        
        Args:
            record: Raw Medline record from BioPython
            
        Returns:
            Standardized metadata dictionary
        """
        # Extract authors
        authors = record.get("AU", [])
        first_author = authors[0] if authors else None
        
        # Extract year from date
        date = record.get("DP", "")
        year = None
        if date:
            # Date format is usually "YYYY Mon DD" or just "YYYY"
            year = date.split()[0] if date else None
        
        # Extract MeSH terms (for classification)
        mesh_terms = record.get("MH", [])
        
        # Build standardized metadata
        metadata = {
            "pmid": record.get("PMID"),
            "doi": record.get("AID", [None])[0] if "AID" in record else None,  # Sometimes DOI is in AID
            "title": record.get("TI", ""),
            "abstract": record.get("AB", ""),
            "authors": authors,
            "first_author": first_author,
            "journal": record.get("JT", ""),  # Full journal name
            "journal_abbr": record.get("TA", ""),  # Journal abbreviation
            "year": year,
            "date": date,
            "mesh_terms": mesh_terms,
            "publication_types": record.get("PT", []),
            "keywords": record.get("OT", []),  # Other terms (author keywords)
        }
        
        logger.info(f"Fetched metadata for: {metadata.get('title', 'Unknown')[:60]}...")
        logger.debug(f"MeSH terms: {mesh_terms}")
        
        return metadata
    
    def get_mesh_terms(self, pmid: str) -> List[str]:
        """
        Get just the MeSH terms for a PMID (lightweight query).
        
        Args:
            pmid: PubMed ID
            
        Returns:
            List of MeSH term strings
        """
        metadata = self.get_metadata_by_pmid(pmid)
        if metadata:
            return metadata.get("mesh_terms", [])
        return []


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    logging.basicConfig(level=logging.INFO)
    
    # Initialize client (provide your email)
    email = os.getenv("NCBI_EMAIL", "your.email@example.com")
    api_key = os.getenv("NCBI_API_KEY")  # Optional
    
    client = PubMedClient(email, api_key)
    
    # Test with a known PMID (example: a PFOA paper)
    print("\n" + "="*70)
    print("Testing PMID lookup:")
    print("="*70)
    
    test_pmid = "36130825"  # Example PFAS paper
    metadata = client.get_metadata_by_pmid(test_pmid)
    
    if metadata:
        print(f"\nTitle: {metadata['title']}")
        print(f"Authors: {', '.join(metadata['authors'][:3])}{'...' if len(metadata['authors']) > 3 else ''}")
        print(f"Journal: {metadata['journal_abbr']} ({metadata['year']})")
        print(f"\nMeSH Terms ({len(metadata['mesh_terms'])}):")
        for term in metadata['mesh_terms'][:10]:
            print(f"  - {term}")
        if len(metadata['mesh_terms']) > 10:
            print(f"  ... and {len(metadata['mesh_terms']) - 10} more")
    
    # Test DOI to PMID conversion
    print("\n" + "="*70)
    print("Testing DOI to PMID conversion:")
    print("="*70)
    
    test_doi = "10.1016/j.scitotenv.2022.157944"
    pmid = client.doi_to_pmid(test_doi)
    print(f"\nDOI: {test_doi}")
    print(f"PMID: {pmid}")
