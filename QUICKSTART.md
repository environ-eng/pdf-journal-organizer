# Quick Start Guide

Get up and running with the PDF Journal Organizer in 15 minutes.

## Prerequisites

- Python 3.10 or higher
- Git installed
- GitHub account (for private repository)
- Claude API key ([get one here](https://console.anthropic.com/))
- VSCode (recommended) with Python extension

## Step 1: GitHub Repository Setup (5 min)

### Create Private Repository

1. Go to GitHub and click "New Repository"
2. Name it: `pdf-journal-organizer`
3. Set to **Private** ✓
4. Do NOT initialize with README (we already have one)
5. Click "Create repository"

### Push Initial Code

```bash
# Navigate to where you want the project
cd ~/projects  # or your preferred location

# Copy the files we just created (you'll do this from where you saved them)
# Or initialize from scratch:

# Initialize git
git init
git add .
git commit -m "Initial commit: Project structure and core extractors"

# Connect to GitHub (replace with your repo URL)
git remote add origin https://github.com/YOUR_USERNAME/pdf-journal-organizer.git
git branch -M main
git push -u origin main
```

## Step 2: Local Development Setup (5 min)

```bash
# Clone your repository (if starting fresh)
git clone https://github.com/YOUR_USERNAME/pdf-journal-organizer.git
cd pdf-journal-organizer

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create your .env file
cp .env.example .env
# Edit .env with your actual values:
# - ANTHROPIC_API_KEY
# - NCBI_EMAIL (your email)
# - SOURCE_PDF_DIR (path to your NAS PDFs)
# - TARGET_LIBRARY_DIR (where organized PDFs will go)
```

## Step 3: Test DOI Extraction (5 min)

Let's verify everything works with a real PDF:

```bash
# Test the DOI extractor on one of your PDFs
python src/extractors/doi_extractor.py "/path/to/sample.pdf"
```

Expected output:
```
Extraction Results for: sample.pdf
------------------------------------------------------------
DOI:  10.xxxx/xxxxx
      Valid format: True
PMID: 12345678
      Valid format: True
```

If you get a DOI or PMID, great! If not, that's okay - we'll use AI classification.

## Step 4: Test PubMed API (Optional)

If you found a PMID above, test the PubMed integration:

```bash
# First, ensure NCBI_EMAIL is set in your .env
python src/extractors/pubmed_client.py
```

This will fetch metadata for a test PMID and show you MeSH terms.

## Step 5: Install Claude Code (Recommended)

Claude Code is a CLI tool that lets you collaborate with Claude on coding tasks.

```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code

# Or using pip (if available)
pip install claude-code

# Test it
claude --version
```

## First Real Task: Process a Test PDF

Let's create a simple test script to process one PDF end-to-end:

```bash
# In your project root, create a test file
touch test_single_pdf.py
```

Then use Claude Code to help build it:

```bash
# From your terminal, in the project directory
claude "Help me write a test script that:
1. Takes a PDF path as argument
2. Extracts DOI/PMID using our doi_extractor
3. If found, fetches metadata from PubMed
4. Prints out what we'd name and organize the file
5. Doesn't actually move anything (dry run)"
```

Claude Code will interactively help you build this script!

## VSCode Setup

### Recommended Extensions

1. **Python** (Microsoft)
2. **Pylance** (Microsoft) 
3. **GitLens** (for better git integration)
4. **GitHub Copilot** (optional, paid)

### Open the project

```bash
code .
```

### Configure Python Interpreter

1. `Cmd+Shift+P` (Mac) or `Ctrl+Shift+P` (Windows)
2. Type "Python: Select Interpreter"
3. Choose the one from `./venv/bin/python`

## Next Learning Steps

### Week 1 Goals:
- [x] Repository created and pushed
- [ ] Process 5 test PDFs manually
- [ ] Document what works/doesn't work
- [ ] Refine taxonomy based on your actual papers

### Try This Exercise:

1. Pick 5 diverse PDFs from your collection:
   - One with clear DOI/PMID
   - One microplastics paper
   - One PBPK modeling paper
   - One regulatory/EPA document
   - One "difficult" paper (scanned, old, etc.)

2. Run the DOI extractor on each

3. For ones with PMIDs, check what MeSH terms PubMed returns

4. Manually note how YOU would classify each one

5. This will help us refine the taxonomy and AI prompts

## Common Issues

**"Module not found" errors:**
```bash
# Make sure virtual environment is activated
which python  # Should show path with 'venv' in it
pip install -r requirements.txt
```

**"Permission denied" on NAS:**
```bash
# Test with a local PDF first
# Copy one PDF to your local machine to test
```

**PubMed API rate limit errors:**
```bash
# Get a free NCBI API key (increases limit to 10/sec):
# https://www.ncbi.nlm.nih.gov/account/settings/
# Add to .env as NCBI_API_KEY
```

## Getting Help

1. **GitHub Issues:** Track bugs and features in your repo
2. **Claude Code:** Ask for help with specific coding tasks
3. **Documentation:** Check `docs/` folder (we'll build this)

## What's Next?

Once you've tested the extractors, we'll move to:

1. **Phase 2:** Building the Haiku classifier
2. **Phase 3:** MeSH term mapping to your taxonomy
3. **Phase 4:** Putting it all together in a batch processor

You're now set up! Start by testing those 5 sample PDFs and see what you learn.

---

**Questions to Consider:**

- Do most of your PDFs have DOIs/PMIDs? (This affects our strategy)
- Are there specific naming conventions you want for different paper types?
- Do you want a separate folder for "Uncategorized" papers that need manual review?

Document your findings and we'll iterate!
