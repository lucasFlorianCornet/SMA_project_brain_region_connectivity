'''
This script intend to load all pre-processed files in NetwokX

Input
------
- path to folder containing edge lists in csv format

Output
-------
- Dictionnary containing Networkx graph for healthy and PD (exported via Pickle)
Or each graph exported as graphml

'''

# import networkx as nx
# import os
# import pandas as pd
# import pickle as pkl

# class LoadNetwork:
#     def __init__(self, folder_path, folder_output_path=None, export_files=None) : #, export_type=None):
#         '''
#         Parameters
#         ----------
#         export_files : str, optional
#         Specifies the export format for the graphs. Options:
#         - 'both': Export as both graphml and pickle.
#         - 'graphml': Export as graphml only.
#         - 'pickle': Export as pickle only.
#         If None, no files are exported.
#         '''
#         self.folder_path = folder_path
#         self.folder_path_output = folder_output_path
#         self.edge_list_summary = None
#         self.graphs_control = []
#         self.graphs_parkinson = []
#         self.export = export_files
#         self.node_labels = None



#     def _create_pandas_df(self, csv_path, full_path=False):
#         '''
#         Create pandas df instance for the current csv_path
#         '''
#         if not full_path:
#             file_path = os.path.join(self.folder_path, csv_path)
#             df = pd.read_csv(file_path, sep=',', header=0)
#         else:
#             df = pd.read_csv(csv_path, header=0)

#         return df
    

#     def _classify_df(self, name):
#         '''
#         Decide whether data is part of healthy or PD cohort
#         return True if group == control, else false
#         '''
#         group_value = self.edge_list_summary.loc[self.edge_list_summary['subject_id'] == name, 'group'].values[0]

#         return group_value =='Control'


#     def _clean_label(self, list_labels):
#         '''
#         Clean node label - remove the '7Networks'
#         '''
#         for i in range(len(list_labels)):  
#             cleaned_label = list_labels.pop(i)
#             cleaned_label = cleaned_label.removeprefix('7networks_')
#             list_labels.insert(i, cleaned_label)

#         return list_labels


#     def _extract_edge_list_summary(self):
#         '''
#         Extract summary file to classify data as control or parkinson
#         '''
#         for folder in os.listdir(self.folder_path):
#             # extract summary to store the files depending on the condition
#             if folder.endswith('csv'):
#                 self.edge_list_summary = self._create_pandas_df(folder)


#     def _extract_csv_path(self):
#         '''
#         Get all FULL csv path from subfolder and store them in self.graph_healthy or self.graph_parkinson:
#         (patient_id, edge_list, node_label)

#         --------------------------
#         PROTOTYPE VERSION
#         --------------------------



#         '''
#         # ensure self._extract_edge_list_summary done
#         self._extract_edge_list_summary()
#         list_control_path = []
#         list_parkinson_path = []

#         for folder in os.listdir(self.folder_path):
#             #  open subfolder and retrieve the labeled csv file
#             if not (folder.endswith('csv') or folder.endswith('json')):
#                 # prepare to open each folder
#                 subfolder_path = os.path.join(self.folder_path, folder)
#                 # use the name to already_classify
#                 control = self._classify_df(folder)
#                 for file in os.listdir(subfolder_path):
#                     if 'labeled' in file:
#                         df_path = os.path.join(subfolder_path, file)
#                         if control :
#                             list_control_path.append(df_path) # add the subject id here
#                         else:
#                             list_parkinson_path.append(df_path)

#         return list_control_path, list_parkinson_path
    

#     def _extract_node_labels(self, df):
#         '''
#         extract node label and instantiate self.node_labels as a dictionnary containing node : label
#         '''
#         nodelist, labellist = df['source'].unique(), df['source_label'].unique()
#         labellist = labellist.tolist()
#         labellist = self._clean_label(labellist)
#         self.node_labels = dict(zip(nodelist, labellist))      


#     def _csv_to_pandas(self):
#         '''
#         Transform path to csv file into pandas
#         '''
#         list_control_df = []
#         list_parkinson_df = []
#         flag = True # flag to send only the first df to extract df labels
#         list_control_path, list_parkinson_path = self._extract_csv_path()

#         for file in list_control_path:
#             # df_control = pd.DataFrame(file)
#             df_control = self._create_pandas_df(file, full_path=True)
#             list_control_df.append(df_control)
#             # send the first processed df to _extract_node_label
#             if flag:
#                 self._extract_node_labels(df_control) 
#                 flag = False

#         for file in list_parkinson_path:
#             # df_parkinson = pd.DataFrame(file)
#             df_parkinson = self._create_pandas_df(file, full_path=True)
#             list_parkinson_df.append(df_parkinson)

#         return list_control_df, list_parkinson_df            


#     def _pandas_to_networkx(self):
#         '''
#         Iterate through self.csv_file_list 
#         '''
#         list_control_df, list_parkinson_df = self._csv_to_pandas()

#         for df in list_control_df:
#             graph = nx.from_pandas_edgelist(df, source='source', target='target',
#                                             edge_attr='weight', create_using=nx.Graph)
#             # add the labels
#             nx.set_node_attributes(graph, self.node_labels, name='label')   
#             # remove node 0 as it is a control node
#             graph.remove_node(0)
#             # add a name to the graph
#             # graph['name'] = 
#             # add graph to the list
#             self.graphs_control.append(graph)

#         for df in list_parkinson_df:
#             graph = nx.from_pandas_edgelist(df, source='source', target='target',
#                                             edge_attr='weight', create_using=nx.Graph)
#             # add the labels
#             nx.set_node_attributes(graph, self.node_labels, name='label')
#             # remove node 0 as it is a control node
#             graph.remove_node(0)
#             # add a name to the graph
#             # graph['name'] = 
#             # add graph to the list
#             self.graphs_parkinson.append(graph)
            

#     def export_to_graphml(self):
#         for i in range(len(self.graphs_control)):
#             name = f'graph_control_{i}.graphml'
#             path = os.path.join(self.folder_path_output, name)
#             graph = self.graphs_control[i]
#             nx.write_graphml(graph, path)

#         for i in range(len(self.graphs_parkinson)):
#             name = f'graph_parkinson_{i}.graphml'
#             path = os.path.join(self.folder_path_output, name)
#             graph = self.graphs_parkinson[i]
#             nx.write_graphml(graph, path)


#     def export_to_pickle(self):
#         pkl_dict = {'control_graphs' : self.graphs_control, 'parkinson_graphs' : self.graphs_parkinson}
#         name = 'graph_dictionnary.pkl'
#         path = os.path.join(self.folder_path_output, name)
#         with open(path, 'wb') as f:
#             pkl.dump(pkl_dict, f)



#     def export_files(self):
#         '''
#         Export Networkx files in the target directory
#         Choose to export as pkl dictionnary or graphml
#         '''
#         if self.export_files:
#             if self.folder_path_output is None:
#                 self.folder_path_output = os.path.join(self.folder_path, 'output')

#             if self.export == 'both':
#                 self.export_to_graphml()
#                 self.export_to_pickle()
#                 print('Graphs succesfully exported as graphml and pickle')

#             elif self.export == 'graphml':
#                 self.export_to_graphml()
#                 print('Graphs succesfully exported as graphml')

#             elif self.export == 'pickle': # this keeps the output in two different format
#                 self.export_to_pickle()
#                 print('Graphs succesfully exported as pickle')


#     def get_graphs(self):
#         '''
#         Get graphs directly
#         '''
#         print('First list contains control graphs, second list contains parkinson graphs')
#         return self.graphs_control, self.graphs_parkinson
        
#         # should we ssave a dictionnary containing graphs? or graphml
#         # plus we should be able to retrieve grpahs directly without exporting necessarily


#     def wrapper(self):
#         self._pandas_to_networkx()
        

import numpy as np
import networkx as nx
from typing import List
from scipy.optimize import linear_sum_assignment

class BPGraphEditDistance:
    """
    BP-GED adapté pour les graphes chargés via LoadNetwork.
    Nœuds : attribut 'label'
    Arêtes : attribut 'weight'
    """

    def __init__(self, g1: nx.Graph, g2: nx.Graph, tau: float) -> None:
        self.g1 = g1
        self.g2 = g2
        self.tau = tau

        # On mappe les indices 0..n aux vrais noms/IDs des nœuds
        self.nodes1 = list(g1.nodes)
        self.nodes2 = list(g2.nodes)
        
        self.n1 = len(self.nodes1)
        self.n2 = len(self.nodes2)
        self.size_c = self.n1 + self.n2

    # ---- Coûts des Nœuds ----
    def cost_node_sub(self, u_id, v_id) -> float:
        # On compare les labels (ex: '7networks_Visual_1' vs '7networks_Visual_2')
        # Si les labels sont des chaînes, on met 0 s'ils sont identiques, 
        # sinon on peut mettre une valeur (ici 0 pour rester simple, ou tau)
        label1 = self.g1.nodes[u_id].get('label', "")
        label2 = self.g2.nodes[v_id].get('label', "")
        
        return 0.0 if label1 == label2 else self.tau

    def cost_node_del(self, u_id) -> float:
        return self.tau

    def cost_node_ins(self, v_id) -> float:
        return self.tau

    def create_cost_matrix(self) -> np.ndarray:
        C = np.full((self.size_c, self.size_c), np.inf)
        # Bloc Delta (en bas à droite) : coût nul
        C[self.n1:, self.n2:] = 0
        
        for i in range(self.n1):
            u = self.nodes1[i]
            # Suppression (Bloc en haut à droite)
            C[i, i + self.n2] = self.cost_node_del(u)

            for j in range(self.n2):
                v = self.nodes2[j]
                # Substitution (Bloc en haut à gauche)
                C[i, j] = self.cost_node_sub(u, v)

        for j in range(self.n2):
            v = self.nodes2[j]
            # Insertion (Bloc en bas à gauche)
            C[j + self.n1, j] = self.cost_node_ins(v)

        return C

    def augment_cost_matrix(self, C: np.ndarray) -> np.ndarray:
        """
        Enrichit la matrice avec la structure locale (degrés pondérés).
        """
        C_star = np.full((self.size_c, self.size_c), np.inf)
        C_star[self.n1:, self.n2:] = 0

        for i in range(self.n1):
            u = self.nodes1[i]
            # Degré pondéré (somme des poids des arêtes adjacentes)
            d1 = self.g1.degree(u, weight='weight')

            # Suppression enrichie
            C_star[i, i + self.n2] = C[i, i + self.n2] + (d1 * self.tau)

            for j in range(self.n2):
                v = self.nodes2[j]
                d2 = self.g2.degree(v, weight='weight')
                
                # Substitution enrichie
                C_star[i, j] = C[i, j] + abs(d1 - d2) * self.tau

        for j in range(self.n2):
            v = self.nodes2[j]
            d2 = self.g2.degree(v, weight='weight')
            # Insertion enrichie
            C_star[j + self.n1, j] = C[j + self.n1, j] + (d2 * self.tau)

        return C_star

    def solve_lsap(self, C_star: np.ndarray) -> List[int]:
        _, col_ind = linear_sum_assignment(C_star)
        return col_ind

    def compute_node_cost(self, C: np.ndarray, col_ind: List[int]) -> float:
        node_cost = 0
        # Coût des substitutions et suppressions de G1
        for i in range(self.n1):
            node_cost += C[i, col_ind[i]]
        
        # Coût des insertions de G2
        for i in range(self.n1, self.size_c):
            if col_ind[i] < self.n2:
                node_cost += C[i, col_ind[i]]
        return node_cost

    def compute_edge_cost(self, col_ind: List[int]) -> float:
        edge_cost = 0
        for i in range(self.size_c):
            if i < self.n1:
                u = self.nodes1[i]
                if col_ind[i] < self.n2: # substitution
                    v = self.nodes2[col_ind[i]]
                    edge_cost += abs(self.g1.degree(u, weight='weight') - 
                                     self.g2.degree(v, weight='weight'))
                else: # deletion
                    edge_cost += self.g1.degree(u, weight='weight')
            elif col_ind[i] < self.n2: # insertion 
                v = self.nodes2[col_ind[i]]
                edge_cost += self.g2.degree(v, weight='weight')
                
        # Chaque arête est comptée deux fois par les calculs de degrés
        return (edge_cost * self.tau) / 2
        
    def compute(self) -> float:
        C = self.create_cost_matrix()
        C_star = self.augment_cost_matrix(C)
        col_ind = self.solve_lsap(C_star)
        
        node_cost = self.compute_node_cost(C, col_ind)
        edge_cost = self.compute_edge_cost(col_ind)
        
        return node_cost + edge_cost