#!/usr/bin/env python3
"""
Setup Validation Script

Run this to verify your development environment is correctly configured.
Tests all dependencies and basic functionality before you start development.
"""

import sys
import subprocess
from pathlib import Path

# ANSI color codes for pretty output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


def print_header(text):
    """Print a section header."""
    print(f"\n{BLUE}{'='*70}")
    print(f"{text}")
    print(f"{'='*70}{RESET}\n")


def test_python_version():
    """Check Python version."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    
    if version.major == 3 and version.minor >= 10:
        print(f"  {GREEN}✓{RESET} Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  {RED}✗{RESET} Python {version.major}.{version.minor}.{version.micro}")
        print(f"  {YELLOW}⚠{RESET}  Requires Python 3.10 or higher")
        return False


def test_package(package_name, import_name=None):
    """Test if a Python package is installed."""
    if import_name is None:
        import_name = package_name.replace("-", "_")
    
    try:
        __import__(import_name)
        print(f"  {GREEN}✓{RESET} {package_name}")
        return True
    except ImportError:
        print(f"  {RED}✗{RESET} {package_name} not found")
        return False


def test_dependencies():
    """Test all required dependencies."""
    print("📦 Checking dependencies...")
    
    packages = [
        ("anthropic", "anthropic"),
        ("python-dotenv", "dotenv"),
        ("pyyaml", "yaml"),
        ("pypdf2", "PyPDF2"),
        ("biopython", "Bio"),
        ("requests", "requests"),
    ]
    
    results = []
    for pkg_name, import_name in packages:
        results.append(test_package(pkg_name, import_name))
    
    return all(results)


def test_env_file():
    """Check if .env file exists."""
    print("🔑 Checking environment configuration...")
    
    env_file = Path(".env")
    if env_file.exists():
        print(f"  {GREEN}✓{RESET} .env file found")
        
        # Check for required variables
        with open(env_file) as f:
            content = f.read()
        
        required_vars = ["ANTHROPIC_API_KEY", "NCBI_EMAIL"]
        missing = []
        
        for var in required_vars:
            if var not in content or f"{var}=your_" in content or f"{var}=" in content and len(content.split(f"{var}=")[1].split("\n")[0].strip()) == 0:
                missing.append(var)
        
        if missing:
            print(f"  {YELLOW}⚠{RESET}  Missing or incomplete variables: {', '.join(missing)}")
            print(f"      Update your .env file with actual values")
            return False
        else:
            print(f"  {GREEN}✓{RESET} Required variables configured")
            return True
    else:
        print(f"  {RED}✗{RESET} .env file not found")
        print(f"      Run: cp .env.example .env")
        print(f"      Then edit .env with your API keys")
        return False


def test_project_structure():
    """Verify project directory structure."""
    print("📁 Checking project structure...")
    
    required_dirs = [
        "src/extractors",
        "src/classifiers",
        "src/organizers",
        "src/database",
        "src/utils",
        "tests",
        "docs",
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"  {GREEN}✓{RESET} {dir_path}/")
        else:
            print(f"  {RED}✗{RESET} {dir_path}/")
            all_exist = False
    
    return all_exist


def test_extractors():
    """Test if extractor modules can be imported."""
    print("🔬 Testing extractor modules...")
    
    try:
        from src.extractors.doi_extractor import DOIExtractor
        print(f"  {GREEN}✓{RESET} DOI Extractor imports successfully")
        
        extractor = DOIExtractor()
        print(f"  {GREEN}✓{RESET} DOI Extractor instantiates")
        return True
    except Exception as e:
        print(f"  {RED}✗{RESET} Error loading extractors: {e}")
        return False


def test_git():
    """Check if git is initialized."""
    print("🔧 Checking Git configuration...")
    
    git_dir = Path(".git")
    if git_dir.exists():
        print(f"  {GREEN}✓{RESET} Git repository initialized")
        
        # Check if remote is configured
        try:
            result = subprocess.run(
                ["git", "remote", "-v"],
                capture_output=True,
                text=True,
                check=True
            )
            if result.stdout.strip():
                print(f"  {GREEN}✓{RESET} Git remote configured")
                return True
            else:
                print(f"  {YELLOW}⚠{RESET}  No git remote configured")
                print(f"      Add your GitHub repo: git remote add origin <url>")
                return True  # Not critical
        except:
            print(f"  {YELLOW}⚠{RESET}  Could not check git remote")
            return True
    else:
        print(f"  {YELLOW}⚠{RESET}  Git not initialized")
        print(f"      Run: git init")
        return False


def main():
    """Run all validation tests."""
    print_header("🧪 PDF Journal Organizer - Setup Validation")
    
    results = {
        "Python Version": test_python_version(),
        "Dependencies": test_dependencies(),
        "Environment": test_env_file(),
        "Project Structure": test_project_structure(),
        "Extractor Modules": test_extractors(),
        "Git Setup": test_git(),
    }
    
    # Summary
    print_header("📊 Validation Summary")
    
    passed = sum(results.values())
    total = len(results)
    
    for name, result in results.items():
        status = f"{GREEN}✓ PASS{RESET}" if result else f"{RED}✗ FAIL{RESET}"
        print(f"  {status}  {name}")
    
    print(f"\n{BLUE}{'─'*70}{RESET}")
    
    if passed == total:
        print(f"\n{GREEN}🎉 All checks passed! You're ready to start development.{RESET}")
        print(f"\n{BLUE}Next steps:{RESET}")
        print(f"  1. Test DOI extraction on a sample PDF")
        print(f"  2. Check QUICKSTART.md for detailed instructions")
        print(f"  3. Start with Phase 1 tasks")
        return 0
    else:
        print(f"\n{YELLOW}⚠  {total - passed} check(s) failed.{RESET}")
        print(f"\n{BLUE}Fix the issues above and run this script again.{RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
