'''
Main file to run all steps
'''


import os
from src.load_network import LoadNetwork

wd = os.getcwd()
folder_path = os.path.join('outputs', 'graphs')
folder_output_path = os.path.join('outputs', 'exported_graphs')
os.makedirs(folder_output_path, exist_ok=True)

file_type_export = 'file_type' # pickle, graphml, both or None
get_graph = False

def main():
    ln = LoadNetwork(folder_path=folder_path, 
                     folder_output_path=folder_output_path,
                     export_files=file_type_export)

    ln.wrapper()
    if get_graph:
        list_graphs_1, list_graphs_2 = ln.get_graphs()
    else:
        ln.export_files()


if __name__ == '__main__':
    main()