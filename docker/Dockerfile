FROM python:3.11-slim

# ── System dependencies ──────────────────────────────────────────────────────
# build-essential + git: needed to compile GED4py
# git-annex + curl: needed to fetch the fMRI dataset from OpenNeuro
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    git-annex \
    curl \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Install Deno (used by git-annex-remote-openneuro)
RUN curl -fsSL https://deno.land/install.sh | sh
ENV DENO_INSTALL="/root/.deno"
ENV PATH="${DENO_INSTALL}/bin:${PATH}"

# Make the OpenNeuro special remote available on PATH
COPY git-annex-remote-openneuro /usr/local/bin/git-annex-remote-openneuro
RUN chmod +x /usr/local/bin/git-annex-remote-openneuro

# ── Dataset download ──────────────────────────────────────────────────────────
# Placed before COPY . so this layer is cached independently of code changes.
# Only re-runs if the lines above change (i.e. the dataset URL or git-annex version).
RUN git config --global user.email "build@sma-project" \
    && git config --global user.name "SMA Build" \
    && git clone https://github.com/OpenNeuroDatasets/ds005892.git /data/ds005892 \
    && cd /data/ds005892 \
    && git annex initremote openneuro \
        type=external externaltype=openneuro \
        encryption=none \
        url=https://openneuro.org/git/0/ds005892 \
    && git annex get sub-*/func/

# ── Python dependencies ──────────────────────────────────────────────────────
# Placed before COPY . so dep installs are cached independently of code changes.
# Step 1: install build-time dependencies first so GED4py can find them
COPY requirements_unified.txt /tmp/requirements_unified.txt
RUN pip install --upgrade pip \
    && pip install numpy==1.26.4 Cython==3.2.4 setuptools==82.0.1

# Step 2: install GED4py without build isolation (it needs the numpy/cython above)
RUN pip install --no-build-isolation \
    "GED4py @ git+https://github.com/chilligerchief/GED4py.git@14eada7778d15dfbaca5fb724b20ed7ff8c2f43d"

# Step 3: install remaining packages
RUN pip install --no-build-isolation -r /tmp/requirements_unified.txt

# ── Project code ─────────────────────────────────────────────────────────────
# COPY . is last among the heavy steps — only fast layers follow it,
# so code changes only invalidate the cheap tail of the build.
WORKDIR /workspace
COPY . /workspace

# Symlink the dataset into the path notebooks expect: /workspace/data/ds005892
RUN mkdir -p /workspace/data && ln -s /data/ds005892 /workspace/data/ds005892

# Create a clean JupyterLab root that only exposes relevant directories
RUN mkdir -p /lab \
    && ln -s /workspace/notebooks /lab/notebooks \
    && ln -s /workspace/src       /lab/src \
    && ln -s /workspace/module    /lab/module \
    && ln -s /workspace/data      /lab/data \
    && ln -s /workspace/outputs   /lab/outputs

# ── Jupyter kernel ───────────────────────────────────────────────────────────
RUN python -m ipykernel install --sys-prefix --name=sma_project --display-name "Python (SMA Project)"

# ── Entrypoint ───────────────────────────────────────────────────────────────
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 8888

ENTRYPOINT ["/entrypoint.sh"]
