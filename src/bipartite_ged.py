import numpy as np
import networkx as nx
from typing import List
from scipy.optimize import linear_sum_assignment

class BPGraphEditDistance:
    """
    Class implementing the Bipartite Graph Edit Distance (BP-GED).
    """

    def __init__(self, g1: nx.Graph, g2: nx.Graph, tau: float) -> None:
        self.g1 = g1
        self.g2 = g2
        self.tau = tau

        # Map matrix indices to actual node IDs to handle non-sequential nodes
        self.nodes1 = list(g1.nodes)
        self.nodes2 = list(g2.nodes)

        self.n1 = len(self.nodes1)
        self.n2 = len(self.nodes2)
        self.size_c = self.n1 + self.n2

    # ---- Node costs ----
    def cost_node_sub(self, u, v) -> float:
        # Comparison based on the 'label' attribute defined in LoadNetwork
        label1 = self.g1.nodes[u].get('label', "")
        label2 = self.g2.nodes[v].get('label', "")
        return 0.0 if label1 == label2 else self.tau

    def cost_node_del(self, u) -> float:
        return self.tau

    def cost_node_ins(self, v) -> float:
        return self.tau

    # ---- Edge costs ----
    def cost_edge_sub(self, e1, e2) -> float:
        return float(0)

    def cost_edge_del(self, e) -> float:
        return self.tau

    def cost_edge_ins(self, e) -> float:
        return self.tau

    def create_cost_matrix(self) -> np.ndarray:
        """
        Creates a cost matrix for the BP GED.
        
        Notes:
        ------
        It takes two input graphs, g1 and g2, and returns the cost matrix.
        The cost matrix is used to determine the cost of different transformations between the two input graphs.
        The transformations include substitution of nodes, deletion of nodes, and insertion of nodes.

        Returns:
        --------
        np.ndarray
            Matrix C
        """

        C = np.full((self.size_c, self.size_c), np.inf)
        C[self.n1:, self.n2:] = 0
        
        for i in range(self.n1):
            u_id = self.nodes1[i]
            # add cost at the top right, on the diagonal 
            C[i, i+self.n2] = self.cost_node_del(u_id)

            for j in range(self.n2):
                v_id = self.nodes2[j]
                # add cost at the bottom left, on the diagonal 
                C[i, j] = self.cost_node_sub(u_id, v_id)

        for j in range(self.n2):
            v_id = self.nodes2[j]
            C[j+self.n1, j] = self.cost_node_ins(v_id)

        return C

    def augment_cost_matrix(self, C: np.ndarray) -> np.ndarray:
        """
        Creates the augmented matrix C*.
        
        Notes:
        ------
        C* uses the node degree information to encode the local edge structure in Matrix C.

        Args:
        -----------
        C: np.ndarray
            Matrix C

        Returns:
        --------
        np.ndarray
            Matrix C*
        """
        C_star = np.full((self.size_c, self.size_c), np.inf)
        C_star[self.n1:, self.n2:] = 0

        for i in range(self.n1):
            u_id = self.nodes1[i]
            node_degree_1 = self.g1.degree(u_id, weight='weight')

            # enrich deleting cost with node degree
            C_star[i, i+self.n2] = C[i, i+self.n2] + (node_degree_1 * self.tau)

            for j in range(self.n2):
                v_id = self.nodes2[j]
                node_degree_2 = self.g2.degree(v_id, weight='weight')

                # enrich inserting cost with node degree
                C_star[j+self.n1, j] = C[j+self.n1, j] + (node_degree_2 * self.tau)
                
                # enrich substitution cost with node degree difference
                C_star[i, j] = C[i, j] + abs(node_degree_1 - node_degree_2) * self.tau

        return C_star


    def solve_lsap(self, C_star: np.ndarray) -> List[int]:
        """
        Computes the optimal assignment.

        Args:
        -----------
        c_star_mat: np.ndarray
            Matrix C*
        
        Returns:
        --------
        col_ind: List[int]
            The column indices associated with the assignment.
        """
        _, col_ind = linear_sum_assignment(C_star)

        return col_ind

    def compute_node_cost(self, C: np.ndarray, col_ind: List[int]) -> float:
        """
        Computes the cost of the node edit operations implied by the assignment.

        Args:
        -----------
        c_mat: np.ndarray
            matrix C
        col_ind: List[int]
            The column indices associated with the assignment.
        
        Returns:
        --------
        float:
            The cost of the node edit operations
        """
        node_cost = 0
        for i in range(self.n1):
            node_cost += C[i, col_ind[i]]
        
        for i in range(self.n1, self.size_c):
            if col_ind[i] < self.n2:
                node_cost += C[i, col_ind[i]]
                
        return node_cost


    def compute_edge_cost(self, col_ind: List[int]) -> float:
        edge_cost = 0
        for i in range(self.size_c):
            if i < self.n1:
                u_id = self.nodes1[i]
                if col_ind[i] < self.n2: # substitution
                    v_id = self.nodes2[col_ind[i]]
                    d1 = self.g1.degree(u_id, weight='weight')
                    d2 = self.g2.degree(v_id, weight='weight')
                    edge_cost += abs(d1 - d2)
                else: # deletion
                    edge_cost += self.g1.degree(u_id, weight='weight')
            elif col_ind[i] < self.n2: # insertion 
                v_id = self.nodes2[col_ind[i]]
                edge_cost += self.g2.degree(v_id, weight='weight')
                
        # divide by 2 since each edge counts as 2
        return (edge_cost * self.tau) / 2
        

    def compute(self) -> float:
        """
        Computes the BPGED between g1 and g2.
        """
        C = self.create_cost_matrix()
        C_star = self.augment_cost_matrix(C)
        col_ind = self.solve_lsap(C_star)
        node_cost = self.compute_node_cost(C, col_ind)
        edge_cost = self.compute_edge_cost(col_ind)
        
        return node_cost + edge_cost