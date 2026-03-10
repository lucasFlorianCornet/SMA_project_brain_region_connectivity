#!/bin/bash

set -e

echo "=========================================="
echo "SMA Project Setup Script"
echo "=========================================="
echo ""

echo "Step 1: Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

required_version="3.11"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python 3.11 or higher is required"
    exit 1
fi
echo "✓ Python version OK"
echo ""

echo "Step 2: Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping creation."
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi
echo ""

echo "Step 3: Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

echo "Step 4: Upgrading pip..."
pip install --upgrade pip --quiet
echo "✓ pip upgraded"
echo ""

echo "Step 5: Installing Python dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt --quiet
echo "✓ Dependencies installed"
echo ""

echo "Step 6: Setting up Jupyter kernel..."
python -m ipykernel install --user --name=sma_project --display-name "Python (SMA Project)"
echo "✓ Jupyter kernel installed"
echo ""

echo "Step 7: Verifying installation..."
python3 << EOF
try:
    import nilearn
    import nibabel
    import networkx
    import pandas
    import matplotlib
    import seaborn
    import sklearn
    import jupyter
    print("✓ All packages imported successfully!")
except ImportError as e:
    print(f"✗ Import error: {e}")
    exit(1)
EOF
echo ""

echo "Step 8: Checking git-annex..."
if command -v git-annex &> /dev/null; then
    echo "✓ git-annex is installed ($(git-annex version --raw))"
else
    echo "⚠ Warning: git-annex is not installed"
    echo "  Install it with: brew install git-annex (macOS)"
fi
echo ""

echo "Step 9: Checking Deno..."
if command -v deno &> /dev/null; then
    echo "✓ Deno is installed ($(deno --version | head -n1))"
else
    echo "⚠ Warning: Deno is not installed"
    echo "  Install it with: curl -fsSL https://deno.land/install.sh | sh"
fi
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Set up the dataset (if not already done):"
echo "   cd ds000245"
echo "   git annex enableremote openneuro url=https://openneuro.org/git/0/ds000245"
echo "   git annex get ."
echo ""
echo "3. Start Jupyter:"
echo "   jupyter notebook"
echo "   or"
echo "   jupyter lab"
echo ""
echo "4. Select the 'Python (SMA Project)' kernel in your notebook"
echo ""
echo "See SETUP.md for detailed instructions."
echo ""
