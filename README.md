# PDF Journal Organizer

AI-powered tool to automatically organize, rename, and classify scientific PDF papers from a personal NAS into a structured journal library.

## Overview

This project uses a tiered processing approach to efficiently organize large collections of scientific PDFs:

1. **DOI/PMID extraction** from PDF metadata (free, authoritative)
2. **PubMed API** for metadata and MeSH classification terms
3. **Claude Haiku** for lightweight AI classification (cost-efficient)
4. **Claude Sonnet** for complex/ambiguous papers (high accuracy)

## Features

- ✅ Extract DOI/PMID from PDF files
- ✅ Query PubMed API for authoritative metadata
- ✅ AI-powered content classification using Claude
- ✅ Hierarchical topic/subtopic organization
- ✅ Standardized filename generation (YYYY-Author-Title format)
- ✅ Batch processing with progress tracking
- ✅ Duplicate detection
- ✅ Dry-run mode for safe testing
- ✅ SQLite database for processed file tracking

## Architecture

```
PDF Input
  ├─> DOI/PMID Extractor
  │     ├─> PubMed API (if found)
  │     │     └─> MeSH Terms → Topic Classification
  │     └─> Text Extraction (if not found)
  │           ├─> Claude Haiku (primary classifier)
  │           │     └─> Confidence Check
  │           └─> Claude Sonnet (fallback for low confidence)
  │
  └─> File Organizer
        ├─> Generate filename: YYYY-MM-DD_FirstAuthor_Title.pdf
        └─> Move to: /Topic/Subtopic/filename.pdf
```

## Topic Taxonomy (Draft)

Based on environmental health and computational toxicology focus:

```
Environmental_Engineering/
  ├─ Tire_Wear_Particles/
  ├─ PFAS_PFOA/
  ├─ Microplastics/
  └─ Air_Quality/

Computational_Modeling/
  ├─ PBPK_Models/
  ├─ Fate_Transport/
  ├─ Exposure_Assessment/
  └─ Monte_Carlo/

Toxicology/
  ├─ Risk_Assessment/
  ├─ Dose_Response/
  ├─ Hazard_Identification/
  └─ Epidemiology/

Regulatory_Science/
  ├─ EPA_Frameworks/
  ├─ ISO_Standards/
  ├─ EU_REACH/
  └─ FDA_Guidance/

New_Approach_Methods/
  ├─ In_Vitro/
  ├─ NAMs/
  ├─ QSAR/
  └─ Read_Across/
```

## Installation

```bash
# Clone repository
git clone <your-private-repo-url>
cd pdf-journal-organizer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API keys
cp .env.example .env
# Edit .env with your Claude API key
```

## Configuration

Edit `config.yaml` to customize:
- Source PDF directory (NAS path)
- Target organized library path
- Topic taxonomy
- Confidence thresholds
- API model preferences (Haiku vs Sonnet)

## Usage

```bash
# Dry run (preview changes, no actual file operations)
python organizer.py --dry-run /path/to/pdfs

# Process single PDF
python organizer.py --file /path/to/paper.pdf

# Batch process directory
python organizer.py --batch /path/to/pdfs

# Force use of Sonnet for higher accuracy
python organizer.py --model sonnet /path/to/pdfs

# Resume interrupted batch
python organizer.py --resume
```

## Development Roadmap

### Phase 1: Foundation (Week 1)
- [x] Repository setup
- [ ] Basic PDF text extraction
- [ ] DOI/PMID regex patterns
- [ ] PubMed API client

### Phase 2: MVP (Week 2)
- [ ] Haiku integration for classification
- [ ] Filename standardization
- [ ] Preview/dry-run functionality
- [ ] Basic error handling

### Phase 3: Classification (Week 3)
- [ ] MeSH term mapping to taxonomy
- [ ] Confidence scoring system
- [ ] Sonnet fallback logic
- [ ] Manual review queue

### Phase 4: Production (Week 4-5)
- [ ] SQLite database integration
- [ ] Batch processing with resume
- [ ] Duplicate detection
- [ ] Progress logging and statistics
- [ ] Unit tests
- [ ] Documentation

### Future Enhancements
- [ ] Web UI for manual review
- [ ] Zotero/Mendeley integration
- [ ] OCR for scanned PDFs
- [ ] Citation graph analysis
- [ ] Full-text search index

## Cost Optimization

**Estimated costs per 1000 PDFs:**
- 60% with DOI/PMID → PubMed API: $0.00
- 35% classified by Haiku: $0.40
- 5% require Sonnet fallback: $0.30
- **Total: ~$0.70 per 1,000 PDFs**

Compare to all-Sonnet approach: ~$6.00 per 1,000 PDFs

## Project Structure

```
pdf-journal-organizer/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── config.yaml
├── organizer.py              # Main CLI entry point
├── src/
│   ├── __init__.py
│   ├── extractors/
│   │   ├── doi_extractor.py  # DOI/PMID from PDF
│   │   ├── text_extractor.py # PDF text extraction
│   │   └── metadata_api.py   # PubMed API client
│   ├── classifiers/
│   │   ├── mesh_mapper.py    # MeSH to taxonomy
│   │   ├── haiku_classifier.py
│   │   └── sonnet_classifier.py
│   ├── organizers/
│   │   ├── filename_gen.py   # Standardized naming
│   │   └── file_mover.py     # Folder organization
│   ├── database/
│   │   └── tracker.py        # SQLite for processed files
│   └── utils/
│       ├── config.py
│       ├── logger.py
│       └── validators.py
├── tests/
│   ├── test_extractors.py
│   ├── test_classifiers.py
│   └── fixtures/             # Sample PDFs for testing
└── docs/
    ├── API.md
    ├── TAXONOMY.md
    └── CONTRIBUTING.md
```

## License

Private project - All rights reserved

## Learning Objectives

This project serves as a hands-on learning experience for:
- Claude Code integration in development workflow
- GitHub version control best practices
- API cost optimization strategies
- Scientific metadata standards (DOI, PMID, MeSH)
- Production-ready Python project structure
- Test-driven development
- VSCode development environment

---

**Status:** 🚧 Active Development
**Last Updated:** January 2026
