# Project Setup Guide

This guide will help you set up the development environment for the Parkinson's Disease Brain Connectivity Analysis project.

## Prerequisites

Before starting, ensure you have the following installed:

- **Git** (for version control)
- **Git-annex** (for managing large data files)
  - macOS: `brew install git-annex`
  - Linux: `sudo apt-get install git-annex`
  - Windows: Download from [git-annex website](https://git-annex.branchable.com/)
- **Deno** (for OpenNeuro special remote)
  - macOS/Linux: `curl -fsSL https://deno.land/install.sh | sh`
  - Or via Homebrew: `brew install deno`
- **Python 3.11+** (for analysis)
  - Check version: `python3 --version`

---

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd SMA_project_brain_region_connectivity
```

---

## Step 2: Set Up Git-Annex for Dataset Access

The fMRI dataset (ds000245) is managed with git-annex to handle large neuroimaging files efficiently.

### 2.1 Clone the Dataset Repository

```bash
git clone https://github.com/OpenNeuroDatasets/ds000245.git
cd ds000245
```

### 2.2 Set Up the OpenNeuro Special Remote

First, make the special remote script executable and add it to your PATH:

```bash
# Option 1: Copy to a directory in your PATH
cp ../git-annex-remote-openneuro ~/.local/bin/
chmod +x ~/.local/bin/git-annex-remote-openneuro

# Option 2: Add the project directory to your PATH (add to ~/.zshrc or ~/.bashrc)
export PATH="$PATH:/path/to/SMA_project_brain_region_connectivity"
chmod +x ../git-annex-remote-openneuro
```

### 2.3 Initialize the OpenNeuro Remote

```bash
# Test that the special remote works
echo "EXTENSIONS" | deno run -A jsr:@openneuro/cli special-remote
# Should output: VERSION 1 and EXTENSIONS

# Initialize the remote
git annex initremote openneuro type=external externaltype=openneuro encryption=none url=https://openneuro.org/git/0/ds000245

# Or if already initialized, enable it
git annex enableremote openneuro url=https://openneuro.org/git/0/ds000245
```

### 2.4 Download the Dataset Files

```bash
# Download all annexed files (this will take some time - ~2.17 GB)
git annex get .

# Or download specific subjects only
git annex get sub-CTL01/ sub-CTL02/
```

### 2.5 Verify the Download

```bash
# Check which files are available locally
git annex whereis

# View repository info
git annex info
```

---

## Step 3: Set Up Python Virtual Environment

Navigate back to the project root directory:

```bash
cd ..  # Go back to SMA_project_brain_region_connectivity
```

### 3.1 Create Virtual Environment

```bash
python3 -m venv venv
```

### 3.2 Activate Virtual Environment

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 3.3 Upgrade pip

```bash
pip install --upgrade pip
```

### 3.4 Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 4: Set Up Jupyter Notebook

### 4.1 Install Jupyter Kernel

```bash
# Install ipykernel in the virtual environment
pip install ipykernel

# Create a Jupyter kernel for this project
python -m ipykernel install --user --name=sma_project --display-name "Python (SMA Project)"
```

### 4.2 Launch Jupyter

```bash
jupyter notebook
```

Or if using JupyterLab:

```bash
jupyter lab
```

### 4.3 Select the Correct Kernel

When you open `parkinson_connectome_analysis.ipynb`:

1. Click on **Kernel** → **Change Kernel**
2. Select **"Python (SMA Project)"**

---

## Step 5: Verify Installation

Run this in a Python shell or Jupyter cell to verify all packages are installed:

```python
import nilearn
import nibabel
import networkx
import pandas
import matplotlib
import seaborn
import sklearn
print("All packages imported successfully!")
```

---
## Step 6: Set Up Bipartite GED Module (Advanced Analysis)

The Bipartite Graph Edit Distance (GED) analysis is stored in a specialized sub-module. Because it requires high-maintenance dependencies (notably `GED4py`), it is encapsulated in its own directory with a dedicated virtual environment.

### Why is this isolated?

1. **Dependency Conflict Prevention:** `GED4py` requires specific legacy versions of `numpy` and `Cython` to compile. Putting these in the main project would break modern packages like `nilearn`.
2. **Compilation Requirements:** This module requires C++ Build Tools. By isolating it, we ensure that team members only interested in the primary analysis don't have to install heavy compiler sets.
3. **Modular Design:** This allows the bipartite dissimilarity logic to be portable and independent of the main pipeline's versioning.

### 6.1 Prerequisites: C++ Build Tools (Windows Only)

Before initializing the environment, you **must** have the C++ compiler installed, or `GED4py` will fail to install.

1. Download the **[Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)**.
2. Run the installer and select the workload: **"Desktop development with C++"**.
3. Ensure **"MSVC v14x - VS 2022 C++ x64/x86 build tools"** and **"Windows 10/11 SDK"** are checked.
4. Install and restart your computer.

### 6.2 Navigate to the Module
```powershell
cd module/bipartite_dissimilarity
```

### 6.3 Initialize the GED Environment
You must install the build dependencies manually before running the requirements file to ensure the compiler can find them.

```powershell
# Create environment
python -m venv venv_ged

# Activate (Windows)
.\venv_ged\Scripts\activate

# Activate (Mac/Linux)
source venv_ged/bin/activate

# 1. Install build-essential tools first
pip install --upgrade pip
pip install numpy Cython setuptools

# 2. Install requirements with build isolation disabled
# This flag is CRITICAL to ensure pip uses the numpy/cython we just installed
pip install --no-build-isolation -r requirements_ged.txt
```

### 6.4 Register the GED Kernel
To use the notebooks in this subfolder, link this environment to Jupyter:

```powershell
pip install ipykernel
python -m ipykernel install --user --name=venv_ged --display-name "Python (GED-Module)"
```

# How to Operate This Project
Since this project uses a Dual-Environment Strategy, follow these best practices:

Which Environment do I use?
- Main Analysis (parkinson_connectome_analysis.ipynb): Use the standard venv and the "Python (SMA Project)" kernel.

- GED Analysis (module/bipartite_dissimilarity/notebooks/): Use the venv_ged and the "Python (GED-Module)" kernel.

Working Across Folders
The GED notebooks are configured to "reach out" and use utility scripts (like graph_utils.py) from the main project root via sys.path manipulation.

- DO NOT copy scripts between folders.

- If you modify a shared script in the root src/ folder, it will automatically update for both the main analysis and the GED module.

---

## Project Structure

```
SMA_project_brain_region_connectivity/
├── ds000245/                           # Dataset (git-annex managed)
├── src/                                # Main shared utilities (graph_utils, etc.)
├── module/
│   └── bipartite_dissimilarity/        # Isolated GED analysis branch
│       ├── venv_ged/                   # Dedicated venv for GED (gitignored)
│       ├── src_bpged/                  # Bipartite GED logic
│       ├── notebooks/                  # GED-specific notebooks
│       └── requirements_ged.txt        # Specialized dependencies (GED4py, Cython)
├── venv/                               # Main project environment (gitignored)
├── parkinson_connectome_analysis.ipynb  # Main analysis notebook
├── requirements.txt                    # Main Python dependencies
└── SETUP.md                            # This file
```

---

## Common Commands Reference

### Git-Annex Commands

```bash
# Download files
git annex get <file-or-directory>

# Check file locations
git annex whereis <file>

# See what files are not yet downloaded
git annex find --not --in=here

# Upload files to remote (if you have write access)
git annex copy --to openneuro

# Drop local copies (keeps in remote)
git annex drop <file>
```

### Virtual Environment Commands

```bash
# Activate environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Deactivate environment
deactivate

# Install new package
pip install <package-name>

# Update requirements.txt after installing new packages
pip freeze > requirements.txt
```

### Jupyter Commands

```bash
# List installed kernels
jupyter kernelspec list

# Remove a kernel
jupyter kernelspec uninstall sma_project

# Start notebook server
jupyter notebook

# Start JupyterLab
jupyter lab
```

---

## Troubleshooting

### Git-Annex Issues

**Problem:** `git-annex-remote-openneuro` not found
- **Solution:** Ensure the script is executable and in your PATH
  ```bash
  chmod +x git-annex-remote-openneuro
  cp git-annex-remote-openneuro ~/.local/bin/
  ```

**Problem:** "url must be configured"
- **Solution:** Run `git annex enableremote openneuro url=https://openneuro.org/git/0/ds000245`

### Python/Jupyter Issues

**Problem:** Kernel not found in Jupyter
- **Solution:** Reinstall the kernel
  ```bash
  source venv/bin/activate
  python -m ipykernel install --user --name=sma_project --display-name "Python (SMA Project)"
  ```

**Problem:** Import errors in notebook
- **Solution:** Ensure you're using the correct kernel and all packages are installed
  ```bash
  source venv/bin/activate
  pip install -r requirements.txt
  ```

**Problem:** `ModuleNotFoundError` even after installing
- **Solution:** Restart the Jupyter kernel (Kernel → Restart)

---

## Team Workflow

### For New Team Members

1. Follow Steps 1-5 above
2. Only download the dataset files you need for your analysis
3. Always activate the virtual environment before working
4. Use the correct Jupyter kernel

### When Adding New Dependencies

```bash
# Activate environment
source venv/bin/activate

# Install package
pip install <new-package>

# Update requirements.txt
pip freeze > requirements.txt

# Commit the updated requirements.txt
git add requirements.txt
git commit -m "Add <package-name> dependency"
git push
```

### When Pulling Updates

```bash
# Pull latest changes
git pull

# Update dependencies if requirements.txt changed
source venv/bin/activate
pip install -r requirements.txt
```

---

## Quick Start Script

For convenience, you can run the automated setup script:

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create the virtual environment
- Install all dependencies
- Set up the Jupyter kernel
- Verify the installation

---

## Additional Resources

- [Git-annex documentation](https://git-annex.branchable.com/)
- [OpenNeuro git access docs](https://docs.openneuro.org/git)
- [Nilearn documentation](https://nilearn.github.io/)
- [NetworkX documentation](https://networkx.org/)
- [BIDS format specification](https://bids-specification.readthedocs.io/)

---

## Support

If you encounter issues:
1. Check the Troubleshooting section above
2. Ask in the team chat
3. Create an issue in the repository

**Team Members:**
- Emil Lavanchy-Wilkinson (@Emil999emil)
- Michal Okrasa (@Michalokrasa)
- Tyler Wilson (@TyMakaveli)
- Lucas Cornet (@lucasFlorianCornet)
