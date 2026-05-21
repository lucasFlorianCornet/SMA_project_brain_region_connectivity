'''
Spectral graph matching adapted for graphs of inequal sizes
Inspired from  : Caelli, T., & Kosinov, S. (2004). An eigenspace projection clustering method for inexact graph matching. IEEE transactions on pattern analysis and machine intelligence, 26(4), 515-519.

'''


import numpy as np
import networkx as nx
from scipy.linalg import eigh
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import davies_bouldin_score
from sklearn.preprocessing import normalize
import warnings


class SpectralGraphMatching:
    def __init__(self, G1, G2, k=3, H=2.0, alpha1=2.5, alpha2=1.0):
        self.G1 = G1
        self.G2 = G2
        self.k = k
        self.H = H
        self.alpha1 = alpha1
        self.alpha2 = alpha2

        # convert to adjacency matrices
        self.A1 = nx.to_numpy_array(G1)
        self.A2 = nx.to_numpy_array(G2)

        # determine the minimum k that works for both graphs
        self.k = min(k, self.A1.shape[0]-1, self.A2.shape[0]-1)
        if self.k <= 0:
            self.k = 1  # At least 1 dimension

    def _dominant_sign_correction(self, eigenvectors):
        '''
        Flip eigenvectors if more negative components exist.
        '''
        corrected = eigenvectors.copy()
        for i in range(eigenvectors.shape[1]):
            if np.sum(eigenvectors[:, i] < 0) > np.sum(eigenvectors[:, i] > 0):
                corrected[:, i] *= -1
        return corrected

    def _renormalize(self, eigenvectors, eigenvalues, k):
        '''        
        Renormalize eigenvectors and eigenvalues (Equations 4-5).
        '''
        V_k = eigenvectors[:, -k:]  # top k eigenvectors
        D_k = eigenvalues[-k:]      # top k eigenvalues

        # Normalize eigenvectors (each column to unit norm)
        V_k_prime = normalize(V_k, axis=0)

        # Normalize eigenvalues
        norm_D = np.linalg.norm(D_k)
        D_k_prime = D_k / norm_D if norm_D > 0 else D_k

        return V_k_prime, D_k_prime

    def _project_vertices(self, adj_matrix):
        '''
        Project vertices into renormalized eigenspace (Equation 6).
        '''
        try:
            eigenvalues, eigenvectors = eigh(adj_matrix)
        except np.linalg.LinAlgError:
            # if eigendecomposition fails return zeros
            return np.zeros((adj_matrix.shape[0], self.k))

        V_k_prime, D_k_prime = self._renormalize(eigenvectors, eigenvalues, self.k)
        V_k_prime = self._dominant_sign_correction(V_k_prime)

        # project each vertex (row of adj_matrix) into the subspace
        projections = adj_matrix @ V_k_prime @ np.diag(D_k_prime)
        return np.nan_to_num(projections, nan=0.0)

    def _compute_sim_db(self, clusters, projections):
        """Compute Davies-Bouldin index (Equation 8)."""
        if len(np.unique(clusters)) < 2:
            return 0.0
        try:
            db_index = davies_bouldin_score(projections, clusters)
            return 1.0 / (1.0 + db_index)  # Convert to similarity
        except:
            return 0.0

    def _compute_sim_set(self, clusters, n1, n2):
        """Compute set similarity (Equation 9)."""
        M = len(np.unique(clusters))
        sim_set = 0.0
        rank_G1 = len(np.unique(clusters[:n1]))
        rank_G2 = len(np.unique(clusters[n1:]))

        for cluster_id in np.unique(clusters):
            mask = (clusters == cluster_id)
            V_G1 = np.sum(mask[:n1])
            V_G2 = np.sum(mask[n1:])

            if (V_G1 + V_G2) == 0:
                continue

            p_i = abs(V_G1 - V_G2) / (V_G1 + V_G2)
            sim_set += (1 - p_i)

        if (rank_G1 + rank_G2) == 0:
            return 0.0
        sim_set /= (rank_G1 + rank_G2)
        return sim_set

    def fit(self):
        """Compute similarity between two graphs (can be different sizes)."""
        # project each graph into its own eigenspace
        proj1 = self._project_vertices(self.A1)
        proj2 = self._project_vertices(self.A2)

        # ensure both projections have the same number of dimensions
        if proj1.shape[1] != proj2.shape[1]:
            min_dim = min(proj1.shape[1], proj2.shape[1])
            proj1 = proj1[:, :min_dim]
            proj2 = proj2[:, :min_dim]

        # combine projections
        n1, n2 = proj1.shape[0], proj2.shape[0]
        combined_proj = np.vstack([proj1, proj2])

        # add binary dimension --> 0 for G1, H for G2
        binary_dim = np.array([0]*n1 + [self.H]*n2).reshape(-1, 1)
        combined_proj = np.hstack([combined_proj, binary_dim])

        # Cluster using AHC
        clustering = AgglomerativeClustering(
            n_clusters=None,
            distance_threshold=0.5,
            linkage='average'
        )
        clusters = clustering.fit_predict(combined_proj)

        # Compute similarity metrics
        sim_db = self._compute_sim_db(clusters, combined_proj)
        sim_set = self._compute_sim_set(clusters, n1, n2)
        sim_graph = self.alpha1 * sim_db + self.alpha2 * sim_set

        return {
            'sim_graph': sim_graph,
            'sim_db': sim_db,
            'sim_set': sim_set,
            'clusters': clusters,
            'projections': combined_proj,
            'G1_nodes': list(self.G1.nodes()),
            'G2_nodes': list(self.G2.nodes())
        }
