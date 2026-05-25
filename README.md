# SMA_project_brain_region_connectivity

### Context and intended goal

We intend to apply network analysis to understand how critical regions of the brain communicate and how this network deteriorates in patients with Parkinson disease. We will to work at different levels:

- Node level: compare and describe key nodes in healthy and Parkinson disease
- Subgraph level: do known interconnected regions differ in Parkinson disease compared to healthy brain?

### Technologies and Datasets

We will work on fMRI (functional Magnetic Resonance Imaging) data. This technology measures change in blood oxygenation, which refers to activity of cerebral regions. The temporal synchronization of these regions can be correlated to give information about functional connectivity between subsequent regions. While the connectivity correlation is computed for every region with each other, we will proceed to filter out the data to keep only statistically significant (p<0.05) and above set threshold for correlation.
In our graph G, nodes are the brain regions, and edges represent connected regions.
We will work on the HCP connectome, which stores data in an adjacency list. The graph size is 1015 : https://braingraph.org/cms/download-pit-group-connectomes/

### Analytical tasks

To identify how certain interconnected regions differ in Parkinson disease, we will compute graph similarity in regions known to regulate motor behavior. This group should comprise between 10 and 20 nodes.

Once similarity computed, we will focus on various key regions and compute centrality measures :

- Degree centrality to assess whether certain nodes are more or less in Parkinson disease
- Betweenness centrality : as it is known that network and neural pathways can physically change, we want to assess whether certain region act more as bridges between known communities in Parkinson Disease
- Eigenvector centrality : as the network change and evolve with the disease, can the relative importance of nodes change altogether?

Finally, we will compute community detection and compare with ground-truth interconnected regions to see how similar these communities are.

### Member's contribution

We intend to contribute equally at each steps.

### Project Timeline

```mermaid
gantt
	title SMA Project Timeline (15 Weeks)
	dateFormat YYYY-MM-DD

	section Kick-off (Weeks 1-4)
	Start :start, 2026-02-17, 3w
	Project proposal :milestone, m1, 2026-03-10, 0d

	section V1 (Weeks 5-6)
	V1 :v1, 2026-03-10, 2w

	section Check Point 1 (Week 6)
	Check point (v1 demo) :milestone, m2, 2026-03-24, 0d

	section V2 (Weeks 7-12)
	V2 :v2, 2026-03-24, 6w

	section Check Point 2 (Week 12)
	Check point (v2 demo) :milestone, m3, 2026-05-05, 0d

	section Report & Demo (Weeks 13-15)
	Final :final, 2026-05-05, 3w

	section Final (Week 15)
	Final presentation :milestone, m4, 2026-05-26, 0d

```

##### Members aliases:

| First name |     Last Name      |      Username      |
| :--------: | :----------------: | :----------------: |
|    Emil    | Lavanchy-Wilkinson |    Emil999emil     |
|   Michal   |       Okrasa       |    Michalokrasa    |
|   Tyler    |       Wilson       |     TyMakaveli     |
|   Lucas    |       Cornet       | lucasFlorianCornet |

---

## Running Locally (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
```

Then launch JupyterLab:

```bash
jupyter lab
```

> **Note:** `requirements.txt` uses unpinned ranges and does not install `GED4py`. For full GED module support use the Docker setup below.

---

## Running the Project with Docker

Docker is the recommended way to run this project. It bundles all dependencies — including the GED module's legacy build requirements — into a single container, so no local Python environment setup is needed.

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- Internet access during `docker build` (to clone and download the ~2.17 GB dataset)

### 1. Build the image

```bash
docker compose build
```

This runs once (or when dependencies change). It installs all Python packages, compiles GED4py, and downloads the `ds005892` dataset from OpenNeuro (~2.17 GB). Expect **~10 minutes** on first build.

**Subsequent rebuilds after code changes are fast** (~1–2 min) because Docker caches the dataset download and dependency install layers. Those layers only re-run if the dataset URL or `requirements_unified.txt` change.

### 2. Start JupyterLab

```bash
docker compose up
```

Open **http://localhost:8888** in your browser. The kernel **"Python (SMA Project)"** has access to all packages from both the main analysis and the GED module. All data is already inside the container — no further setup needed.

To stop:

```bash
docker compose down
```

### Quick Demo Mode (< 2 min execution)

For a fast demonstration with reduced data (6 subjects, 100 ROIs, no expensive computations):

```bash
# Build once (same image as main)
docker compose build

# Run in demo mode on port 8889
docker compose -f docker-compose-demo.yml up
```

Open **http://localhost:8889** in your browser. The demo mode:

- Processes only 2 subjects per group (6 total vs 55)
- Uses 100 ROIs instead of 400 (faster time-series extraction)
- Skips small-worldness computation (the expensive random-graph generation)
- Runs in under 2 minutes vs ~10+ minutes for full analysis

To stop:

```bash
docker compose -f docker-compose-demo.yml down
```

### 3. Run all the notebooks in predefined order

Run the notebooks in the `notebooks/` directory in numerical order. Each notebook depends on outputs produced by the previous one.

| Notebook                                             | Description                                                                                                                                                                                                                               |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `00_data_loading.ipynb`                              | Loads fMRI time series, computes connectivity matrices with bandpass filtering, applies a proportional threshold (top 10% of edges), and exports per-subject edge-list CSVs to `outputs/graphs/`. **Must be run first.**                  |
| `01_global_measures.ipynb`                           | Computes whole-graph (global) measures per subject — density, clustering coefficient, shortest path length, communicability, and diffusion distance — and compares them across Control vs Parkinson groups.                               |
| `02_centrality.ipynb`                                | Computes node-level centrality measures (degree, strength, closeness, betweenness, eigenvector) per subject and compares distributions across groups, with a focus on somatomotor ROIs.                                                   |
| `03_similarity.ipynb`                                | Computes pairwise node similarity measures (vertex similarity, Jaccard, cosine) and compares them across groups, targeting motor-relevant brain regions.                                                                                  |
| `04_community_detection.ipynb`                       | Applies Louvain, Greedy Modularity, Label Propagation, and Girvan-Newman community detection on a single subject graph and on positive/negative edge subgraphs.                                                                           |
| `05_community_detection_iterable_v2.nbconvert.ipynb` | Iterates community detection across all subjects; saves per-subject community maps and a summary CSV (`community_reports_summary.csv`).                                                                                                   |
| `06_graph_analysis_v2.ipynb`                         | Batch-processes all subject graphs using the community maps from notebook 05; produces per-subject community tables, interaction heatmaps, and aggregate CSVs in `outputs/graphs/`.                                                       |
| `07_subgraph_dissimilarity.ipynb`                    | Computes pairwise subgraph dissimilarity (BP-GED and Spectral Graph Matching) across all Yeo-network subgraphs, benchmarks the algorithms, and runs statistical tests (Kruskal-Wallis, Mann-Whitney U). Requires GED4py — **use Docker**. |
| `08_cosmograph_rendering.ipynb`                      | Interactive graph visualisation using the Cosmograph widget (optional, for exploration only).                                                                                                                                             |

> **Note:** Notebook `07_subgraph_dissimilarity.ipynb` requires the `GED4py` library, which is only available in the Docker environment.
