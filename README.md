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

##### Members aliases:

| First name |     Last Name      |      Username      |
| :--------: | :----------------: | :----------------: |
|    Emil    | Lavanchy-Wilkinson |    Emil999emil     |
|   Michal   |       Okrasa       |    Michalokrasa    |
|   Tyler    |       Wilson       |     TyMakaveli     |
|   Lucas    |       Cornet       | lucasFlorianCornet |
