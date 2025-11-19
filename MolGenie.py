import warnings
warnings.filterwarnings('ignore')
import json
from rdkit import Chem
import rich
import networkx
import obonet
import os


molgenie_url = "/home/nikki/data/molecule_data/mol_classes_ext_2024-12-06.obo"
class MolGenie:

    def __init__(self, molgenie_url=molgenie_url):

        self.molgenie_url = molgenie_url
        self.graph = obonet.read_obo(self.molgenie_url)
        
        self.id_to_name = {id_: data.get('name') for id_, data in self.graph.nodes(data=True)}
        self.name_to_id = {data['name']: id_ for id_, data in self.graph.nodes(data=True)}

        self.all_smiles = []
        for id_, data in self.graph.nodes(data=True):
            if 'smiles' in data:
                self.all_smiles.append(data['smiles'])
            else:
                self.all_smiles.append(None)
        self.all_nodes_dict = []
        for id_, data in self.graph.nodes(data=True):
            d = {'id': id_}
            for k, v in data.items():
                d[k] = v[0] if isinstance(v, list) else v
            dict_text = json.dumps(d, indent=2)
            self.all_nodes_dict.append(json.loads(dict_text))
        self.all_mols = []
        for smiles in self.all_smiles:
            if smiles:
                try:
                    mol = Chem.MolFromSmiles(smiles[0])
                    self.all_mols.append(mol)
                except:
                    self.all_mols.append(None)
            else:
                self.all_mols.append(None)

        if not os.path.exists(molgenie_url):
            assert False, f"File {molgenie_url} does not exist"

        print(f"MolGenie Substructure Extractor initialized with ontology of {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
        print(f"All available substructures in MolGenie: {len([s for s in self.all_mols if s is not None])}")
        rich.get_console().print("[green]DONE initializing MolGenie Substructure Extractor[/green]")

    def search_substructure(self, mol):
        subs = []
        smiles = set()
        for i, smarts_mol in enumerate(self.all_mols):
            if not smarts_mol:
                continue
            matches = mol.GetSubstructMatches(query=smarts_mol)
            if not matches:
                continue
            node = self.all_nodes_dict[i]
            smart_smiles = Chem.MolToSmiles(smarts_mol)
            if smart_smiles not in smiles:
                smiles.add(smart_smiles)
            else:
                continue
            descendants = [self.id_to_name[descendant] for descendant in networkx.descendants(self.graph, node['id'])]
            
            subs.append({
                'molgenie': node,
                'indices': matches,
                'descendants': descendants
            })
        return subs,smiles
    


# if __name__ == "__main__":
#     molgenie = MolGenie()
#     mol = Chem.MolFromSmiles("CC1=CC2=C(C(SC(C3=C(F)C(F)=C(C)C4=NSN=C34)=C5)=C5C2(CC(CC)CCCC)CC(CC)CCCC)S1")
#     subs = molgenie.search_substructure(mol)
#     print(subs)
#     print("DONE")