
import re
import pubchempy as pcp
from rdkit import Chem
from rdkit.Chem import AllChem,DataStructs,Draw, rdDepictor
from rdkit.Chem.Draw import IPythonConsole, rdMolDraw2D
from IPython.display import display, HTML, SVG
import json
import matplotlib.pyplot as plt
from math import ceil
from PIL import Image
import os
import math
import pandas as pd
import time
import CNER_template
IPythonConsole.ipython_useSVG = True 
# draw_options = Draw.DrawingOptions()
draw_options = Draw.rdMolDraw2D.MolDrawOptions()
draw_options.addAtomIndices = True

class Mol:
    def __init__(self, imol):
        self.imol = imol
        self.name = imol["name"]
        # self.official_caption = imol["official_caption"]
        self.IUPAC = imol["IUPAC"]
        self.SMILES = imol["SMILES"]
        self.comAndCon_caption = None
        self.chiral_caption = None
        self.conjugation_caption = None
        if os.path.exists(imol['ComAndCon_caption_path']):
            comAndcon_data = json.load(open(imol['ComAndCon_caption_path']))
            if 'Interpretation' in comAndcon_data:
                self.comAndCon_caption = comAndcon_data['Interpretation']
        if os.path.exists(imol['chiral_caption_path']):
            chiral_data = json.load(open(imol['chiral_caption_path']))
            if not checkNaN(chiral_data):
                self.chiral_caption  =chiral_data['refined_sentence']
        if os.path.exists(imol['conjugation_caption_path']):
            conjudation_data = json.load(open(imol['conjugation_caption_path']))
            if 'caption' in conjudation_data:
                self.conjugation_caption = conjudation_data['caption']
        self.mol = Chem.MolFromSmiles(self.SMILES)

class PubchemAPI:
    def __init__(self):
        pass

    def get_smiles_from_pubchem(self, name):
        try:
            compounds = pcp.get_compounds(name, 'name')
            if len(compounds) == 0:
                print(f"No compounds found for {name}")
                return None
            smiles = compounds[0].isomeric_smiles
            inchi = compounds[0].inchi
            iupac_name = compounds[0].iupac_name
            synonyms = compounds[0].synonyms

            return smiles,inchi,iupac_name,synonyms
        except Exception as e:
            print(f"Error fetching SMILES for {name}: {e}")
            print(f"Note that the name must match the PubChem database exactly. Please check the name and try again.")
            return None
        
    def show_chemical_info(self, name, pubchem_pool, pubchem_substructure_path,show_image=True):
        if name in pubchem_pool:
            result = pubchem_pool[name]
        else:
            result= self.get_smiles_from_pubchem(name)
            savename = os.path.join(pubchem_substructure_path,'%s.json'%(name))
            if result is not None:
                ChemicalName2structure = {}
                ChemicalName2structure[name] = {}
                smiles,inchi,iupac_name,synonyms = result
                ChemicalName2structure[name]['name'] = name
                ChemicalName2structure[name]['smiles'] = smiles
                ChemicalName2structure[name]['inchi'] = inchi
                ChemicalName2structure[name]['iupac_name'] = iupac_name
                ChemicalName2structure[name]['synonyms'] = synonyms
                with open(savename, 'w', encoding='utf-8') as writer:
                    json.dump(ChemicalName2structure, writer, ensure_ascii=False, indent=4)
                pubchem_pool[name]['name'] = name
                pubchem_pool[name]['smiles'] = smiles
                pubchem_pool[name]['inchi'] = inchi
                pubchem_pool[name]['iupac_name'] = iupac_name
                pubchem_pool[name]['synonyms'] = synonyms
        if result is not None:
            smiles,inchi,iupac_name,synonyms = result
            print(f"SMILES: {smiles}")
            print(f"InChI: {inchi}")
            print(f"IUPAC Name: {iupac_name}")
            mol = Chem.MolFromSmiles(smiles)
            img = mol2svg(mol, size=(300,300))
            if show_image:
                display(SVG(img))
            return result,pubchem_pool
        else:
            print(f"Could not retrieve chemical information for {name}")
            return None

class CheBiAPI:
    def __init__(self, supplier_path):
        self.supplier = Chem.SDMolSupplier(supplier_path)
            
    def search_by_chebi_id(self,target_id):
        for mol in self.supplier:
            if mol is not None and mol.HasProp("ChEBI ID"):
                if mol.GetProp("ChEBI ID") == target_id:
                    return mol
        return None

    def search_by_name(self, target_name):
        for mol in self.supplier:
            if mol is not None and mol.HasProp("ChEBI Name"):
                if mol.GetProp("ChEBI Name").lower() == target_name.lower():  # Case-insensitive
                    return mol
        return None

    def search_by_smiles(self, target_smiles):
        for mol in self.supplier:
            if mol is not None:
                mol_smiles = Chem.MolToSmiles(mol, isomericSmiles=True)
                if mol_smiles == target_smiles:
                    return mol
        return None


    def search_by_substructure(self, query_mol):
        matches = []
        for mol in self.supplier:
            if mol is not None and mol.HasSubstructMatch(query_mol):
                matches.append(mol)
        return matches


    def search_by_similarity(self,target_fp, threshold=0.8):
        matches = []
        for mol in self.supplier:
            if mol is not None:
                fp = AllChem.RDKFingerprint(mol)
                similarity = DataStructs.TanimotoSimilarity(target_fp, fp)
                if similarity >= threshold:
                    matches.append((mol, similarity))
        return sorted(matches, key=lambda x: x[1], reverse=True)  # Sort by similarity


    def search_by_IUPAC(self, target_iupac_name):
        found_mol = None
        for mol in self.supplier:
            if mol is not None:  # Ensure valid molecule
                # Check for a property that stores the IUPAC name
                if mol.HasProp("IUPAC_Name"):  # Modify if needed based on the actual field name
                    mol_iupac_name = mol.GetProp("IUPAC_Name").strip().lower()
                    if mol_iupac_name == target_iupac_name.lower():  # Case-insensitive comparison
                        found_mol = mol
                        break  # Stop searching once found

        # Display results
        if found_mol:
            print(f"Molecule with IUPAC name '{target_iupac_name}' found!")
        else:
            print(f"Molecule with IUPAC name '{target_iupac_name}' not found in the SDF file.")
            
            
    def show_chemical_info(self, name, show_image=True):
        result= self.get_smiles_from_pubchem(name)
        if result is not None:
            smiles = result[0].isomeric_smiles
            inchi = result[0].inchi
            iupac_name = result[0].iupac_name
            print(f"SMILES: {smiles}")
            print(f"InChI: {inchi}")
            print(f"IUPAC Name: {iupac_name}")
            mol = Chem.MolFromSmiles(smiles)
            img = mol2svg(mol, size=(300,300))
            if show_image:
                display(SVG(img))
            return smiles,inchi,iupac_name
        else:
            print(f"Could not retrieve chemical information for {name}")
            return None

        
def colorHTML(text: str, color=None):
    if color is None:
        display(HTML(text))
    else:
        display(HTML(color.format(text)))

def _show_atom_number(mol, label="atomNote"):
    for atom in mol.GetAtoms():
        atom.SetProp(label, str(atom.GetIdx()))
    return mol

def is_valid_molecule(smiles):
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return False
        return True
    except:
        return False

def mol2svg(mol, size=(512,512), kekulize = True, index = False,
            highlight_atom_indices=None, highlight_atom_colors=None):
    
    
    
    mc = Chem.Mol(mol.ToBinary())
    if kekulize:
        try:
            Chem.Kekulize(mc)
        except:
            mc = Chem.Mol(mol.ToBinary())
    if not mc.GetNumConformers():
        rdDepictor.Compute2DCoords(mc)
    if index:
        mc = _show_atom_number(mc)
    drawer = rdMolDraw2D.MolDraw2DSVG(size[0],size[1])
    if highlight_atom_indices and highlight_atom_colors:
        assert len(highlight_atom_indices) == len(highlight_atom_colors), "Length of highlight_atom_indices and highlight_atom_colors should be the same"
        drawer.DrawMolecule(
                    mc,
                    highlightAtoms=highlight_atom_indices,
                    highlightAtomColors=highlight_atom_colors
                )
    else:
        drawer.DrawMolecule(mc)
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText()
    return svg.replace('svg:','')



def generate_chirality_caption(smiles):
    # Get the Periodic Table from RDKit
    ptable = Chem.GetPeriodicTable()
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return f"Error: Invalid SMILES string -> {smiles}"
    
    # Assign stereochemistry
    Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
    
    # Find chiral centers
    chiral_centers = Chem.FindMolChiralCenters(mol, includeUnassigned=False)

    if not chiral_centers:
        return None



    # Generate grounding and caption info
    grounding_info = ["The molecule contains the following chiral centers:"]
    # Generate caption
    start_caption = "The molecule contains %d chiral centers:" %(len(chiral_centers))
    S_configuration_caption = "%d have the (S) configuration"
    R_configuration_caption = "%d have the (R) configuration."
    captions = []
    S_num = 0
    R_num = 0
    S_grounding_caption = []
    R_grounding_caption = []
    S_grounding_indexes = []
    R_grounding_indexes = []
    atom_shortnames = [atom.GetSymbol() for atom in mol.GetAtoms()]

    for atom_idx, config in chiral_centers:
        atom = mol.GetAtomWithIdx(atom_idx)
        atom_shortname = atom_shortnames[atom_idx]
        atom_name = ptable.GetElementName(ptable.GetAtomicNumber(atom_shortname))
        if config=="S":
            S_num  = S_num+1
            S_grounding_caption.append(f"- {atom_name} at position {atom_idx} has a {config} configuration.")
            S_grounding_indexes.append((atom_idx,))
        elif config=="R":
            R_num  = R_num+1
            R_grounding_caption.append(f"- {atom_name} at position {atom_idx} has a {config} configuration.")
            R_grounding_indexes.append((atom_idx,))

    
    S_grounding_result ={}
    R_grounding_result ={}
    if len(chiral_centers)>0:
        captions.append(start_caption)
    
    if S_num>0:
        S_configuration_caption = S_configuration_caption%S_num
        captions.append(' '+ S_configuration_caption)
        S_grounding_result  = {
            "sub_name": S_configuration_caption,
            "sub_smiles":None,
            "matches":S_grounding_indexes
        }

    if R_num>0:
        R_configuration_caption = R_configuration_caption%R_num
        if S_num>0:
            captions.append(', and ' + R_configuration_caption)
        else:
            captions.append(R_configuration_caption)
        R_grounding_result  = {
            "sub_name": R_configuration_caption,
            "sub_smiles":None,
            "matches":R_grounding_indexes
        }

    else:
        captions.append('.')

    if R_num==0 and S_num==0:
        return None
    return "\n".join(S_grounding_caption+R_grounding_caption),S_grounding_result,R_grounding_result,  "".join(captions)

def extract_json_from_text(text: str) -> dict:
    """
    Extracts and parses JSON from a text string containing a JSON block.
    
    Args:
        text (str): Input text containing a JSON block (e.g., ```json {...}```)
        
    Returns:
        dict: Parsed JSON content, or None if not found/invalid
    """
    # Look for JSON code blocks (```json ... ```)
    json_block_match = re.search(r'```json\s*({.*?})\s*```', text, re.DOTALL)
    
    if json_block_match:
        json_str = json_block_match.group(1)
    else:
        # Fallback: Look for outermost curly braces
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        if start_idx == -1 or end_idx == -1:
            return None
        json_str = text[start_idx:end_idx+1]

    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None
    
def extract_dict_from_text(output_text):
    """
    Extracts a dictionary from the model's output text.
    This function handles imperfect formatting, incomplete outputs, and includes keys with empty values.
    """
    extracted_dict = {}
    # Correct common quotation mark issues and normalize text
    corrected_text = output_text.replace('“', '"').replace('”', '"').replace("'", '"')
    
    # Matches patterns like:
    # "key": "value"
    # "key": "value
    # "key": 
    # "key"
    pattern = r'''
        ["']               # Opening quote
        (?P<key>[^"']+)    # Key (any characters except quotes)
        ["']               # Closing quote
        (?:                # Non-capturing group for optional value
            \s*[:=]\s*     # Colon or equal sign with optional whitespace
            ["']?          # Optional opening quote for value
            (?P<value>[^"']*)   # Value (any characters except quotes)
            ["']?          # Optional closing quote for value
        )?                 # The entire value part is optional
    '''
    regex = re.compile(pattern, re.VERBOSE)
    matches = regex.finditer(corrected_text)
    
    for match in matches:
        key = match.group('key').strip()
        value = match.group('value')
        if value is not None:
            value = value.strip()
        else:
            value = ''
        extracted_dict[key] = value
    if len(extracted_dict) == 0:
        assert False, "No JSON dictionary found in the LLM output."
    if 'caption' not in extracted_dict:
        assert False, f"No 'caption' key found in the JSON dictionary {extracted_dict}."
    return extracted_dict


def show_substructures_grid(names,mols, n_col=5):
    # Define grid size
    n_row = ceil(len(mols) / n_col)

    # Create figure
    fig, axes = plt.subplots(n_row, n_col, figsize=(12, 3 * n_row))

    # Flatten axes for easy iteration
    axes = axes.flatten()

    # Draw molecules
    for i, mol in enumerate(mols):
        ax = axes[i]
        img = Draw.MolToImage(mol)
        ax.imshow(img)
        ax.set_title(names[i], fontsize=10)
        ax.axis("off")

    # Hide empty subplots if rows are not completely filled
    for j in range(i + 1, len(axes)):
        axes[j].axis("off")

    plt.tight_layout()
    plt.show()   
    

def conjugation_grounding(smiles):
    mol = Chem.MolFromSmiles(smiles)
    pi_pi_bonds = []
    pipi_ground_result = []
    pipi_all_matches = []
    aromatic_bonds = []
    p_pi_atoms = []
    p_pi_ground_result = []
    p_pi_all_matches = []
    pipi_all_ground_result = None  # Add this line
    p_pi_all_ground_result = None  # Add this line
    # Detect π-π conjugation (conjugated double bonds and aromaticity)
    for bond in mol.GetBonds():
        atom1 = bond.GetBeginAtom()
        atom2 = bond.GetEndAtom()
        bond_type = bond.GetBondType()

        # π-π Bonds: Conjugated Double Bonds
        if bond.GetIsConjugated() and bond_type in [Chem.BondType.DOUBLE, Chem.BondType.SINGLE]:
            if atom1.GetHybridization() == Chem.HybridizationType.SP2 and atom2.GetHybridization() == Chem.HybridizationType.SP2:
                pi_pi_bonds.append({
                    "atom1_idx": atom1.GetIdx(),
                    "atom1_symbol": atom1.GetSymbol(),
                    "atom2_idx": atom2.GetIdx(),
                    "atom2_symbol": atom2.GetSymbol(),
                    "bond_index": bond.GetIdx(),
                    "bond_type": "DOUBLE" if bond_type == Chem.BondType.DOUBLE else "SINGLE"
                })
                if bond_type == Chem.BondType.DOUBLE:
                    bond_str = '='
                else:
                    bond_str = "-"
                sub_smiles = "%s%s"%(atom1.GetSymbol(),atom2.GetSymbol())
                ipipi_bond_result = {
                    "sub_name":'%s%s%s'%(atom1.GetSymbol(),bond_str,atom2.GetSymbol()),
                    "sub_smiles":sub_smiles,
                    "matches":[atom1.GetIdx(),atom2.GetIdx()]
                }
                pipi_ground_result.append(ipipi_bond_result)
                pipi_all_matches.append((atom1.GetIdx(),atom2.GetIdx()))

        # Aromatic Bonds
        if bond.GetIsAromatic():
            aromatic_bonds.append({
                "atom1_idx": atom1.GetIdx(),
                "atom1_symbol": atom1.GetSymbol(),
                "atom2_idx": atom2.GetIdx(),
                "atom2_symbol": atom2.GetSymbol(),
                "bond_index": bond.GetIdx(),
                "bond_type": "AROMATIC"
            })

    if len(pipi_ground_result)>0:
       pipi_all_ground_result = {
            "sub_name":'%d π-π conjugation'%(len(pipi_ground_result)),
            "sub_smiles":None,
            "matches":pipi_all_matches
        }
    # Detect p-π conjugation (lone pair-π interactions)
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() in [7, 8, 16]:  # N, O, S (potential lone pair donors)
            if atom.GetHybridization() == Chem.HybridizationType.SP2:  # Lone pair in p-orbital
                for neighbor in atom.GetNeighbors():
                    bond = mol.GetBondBetweenAtoms(atom.GetIdx(), neighbor.GetIdx())
                    if bond and bond.GetIsConjugated():
                        p_pi_atoms.append({
                            "atom_idx": atom.GetIdx(),
                            "atom_symbol": atom.GetSymbol()
                        })
                        ip_pi_bond_result = {
                            "sub_name":'%s'%(atom.GetSymbol()),
                            "sub_smiles":'%s'%(atom.GetSymbol()),
                            "matches":(atom.GetIdx(),)
                        }
                        p_pi_ground_result.append(ip_pi_bond_result)
                        p_pi_all_matches.append((atom.GetIdx(),))
                        break  # Only mark each atom once
    if len(p_pi_ground_result)>0:
       p_pi_all_ground_result = {
            "sub_name":'%d p-π conjugation'%(len(p_pi_ground_result)),
            "sub_smiles":None,
            "matches":p_pi_all_matches
        }
    return pipi_ground_result,pipi_all_ground_result,p_pi_ground_result,p_pi_all_ground_result



def generate_detailed_report(smiles, pi_pi_bonds, aromatic_bonds, p_pi_atoms):
    report = f"🔬 **Detailed Conjugation Analysis for Molecule:**\n\nSMILES: {smiles}\n\n"

    # π-π Bonds
    if len(pi_pi_bonds)>0:
        report += "**There are %d π-π Conjugation Bonds:**\n"%len(pi_pi_bonds)
    else:
        report += "**There are no π-π Conjugation Bonds**"
    for bond in pi_pi_bonds:
        report += f"- Bond between **{bond['atom1_symbol']} (Index {bond['atom1_idx']})** and **{bond['atom2_symbol']} (Index {bond['atom2_idx']})** | Type: {bond['bond_type']}\n"

    # Aromatic Bonds
    if aromatic_bonds:
        report += "\n**Aromatic Bonds:**\n"
        for bond in aromatic_bonds:
            report += f"- Bond between **{bond['atom1_symbol']} (Index {bond['atom1_idx']})** and **{bond['atom2_symbol']} (Index {bond['atom2_idx']})** | Type: AROMATIC\n"

    # p-π Atoms
    if p_pi_atoms:
        report += "\n**p-π Conjugation Atoms:**\n"
        for atom in p_pi_atoms:
            report += f"- **{atom['atom_symbol']} (Index {atom['atom_idx']})** contributes to lone pair-π interactions\n"

    return report

def generate_llm_input(smiles, pi_pi_bonds, aromatic_bonds, p_pi_atoms):
    llm_input = f"🔬 **Analyzing Conjugation in Molecule:**\n\nSMILES: {smiles}\n\n"
    
    # π-π Bonds
    if pi_pi_bonds:
        llm_input += "Detected %d π-π Bonds: \n" %len(pi_pi_bonds)
        for bond in pi_pi_bonds:
            if bond["bond_type"]=="DOUBLE":
            # llm_input += f"- {bond['atom1_symbol']} (Index {bond['atom1_idx']}) = {bond['atom2_symbol']} (Index {bond['atom2_idx']})\n"
                llm_input += f"- Bond between **{bond['atom1_symbol']}** and **{bond['atom2_symbol']}** | Type: DOUBLE\n"
            elif bond["bond_type"]=="SINGLE":
                llm_input += f"- Bond between **{bond['atom1_symbol']}** and **{bond['atom2_symbol']}** | Type: SINGLE\n"

    # Aromatic Bonds
    if aromatic_bonds:
        llm_input += "\n**Detected %d Aromatic Bonds:**\n"%len(aromatic_bonds)
        for bond in aromatic_bonds:
            llm_input += f"- Bond between **{bond['atom1_symbol']}** and **{bond['atom2_symbol']}** | Type: AROMATIC\n"


    # p-π Atoms
    llm_input += "\nDetected %d p-π Atoms:\n"%(len(p_pi_atoms))
    for atom in p_pi_atoms:
        llm_input += f"- {atom['atom_symbol']}\n"

    return llm_input


def detect_conjugation(smiles):
    mol = Chem.MolFromSmiles(smiles)
    pi_pi_bonds = []
    aromatic_bonds = []
    p_pi_atoms = []


    # Detect π-π conjugation (conjugated double bonds and aromaticity)
    for bond in mol.GetBonds():
        atom1 = bond.GetBeginAtom()
        atom2 = bond.GetEndAtom()
        bond_type = bond.GetBondType()

        # π-π Bonds: Conjugated Double Bonds
        if bond.GetIsConjugated() and bond_type in [Chem.BondType.DOUBLE, Chem.BondType.SINGLE]:
            if atom1.GetHybridization() == Chem.HybridizationType.SP2 and atom2.GetHybridization() == Chem.HybridizationType.SP2:
                pi_pi_bonds.append({
                    "atom1_idx": atom1.GetIdx(),
                    "atom1_symbol": atom1.GetSymbol(),
                    "atom2_idx": atom2.GetIdx(),
                    "atom2_symbol": atom2.GetSymbol(),
                    "bond_index": bond.GetIdx(),
                    "bond_type": "DOUBLE" if bond_type == Chem.BondType.DOUBLE else "SINGLE"
                })

        # Aromatic Bonds
        if bond.GetIsAromatic():
            aromatic_bonds.append({
                "atom1_idx": atom1.GetIdx(),
                "atom1_symbol": atom1.GetSymbol(),
                "atom2_idx": atom2.GetIdx(),
                "atom2_symbol": atom2.GetSymbol(),
                "bond_index": bond.GetIdx(),
                "bond_type": "AROMATIC"
            })


    # Detect p-π conjugation (lone pair-π interactions)
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() in [7, 8, 16]:  # N, O, S (potential lone pair donors)
            if atom.GetHybridization() == Chem.HybridizationType.SP2:  # Lone pair in p-orbital
                for neighbor in atom.GetNeighbors():
                    bond = mol.GetBondBetweenAtoms(atom.GetIdx(), neighbor.GetIdx())
                    if bond and bond.GetIsConjugated():
                        p_pi_atoms.append({
                            "atom_idx": atom.GetIdx(),
                            "atom_symbol": atom.GetSymbol()
                        })
                        break  # Only mark each atom once

    return mol, pi_pi_bonds, aromatic_bonds, p_pi_atoms


def visualize_conjugation(smiles, save_path="conjugation_output.png"):
    mol, pi_pi_bonds, aromatic_bonds, p_pi_atoms = detect_conjugation(smiles)

    # Ensure the molecule has a conformer (Fix for "ValueError: Bad Conformer Id")
    mol = Chem.AddHs(mol)  # Add hydrogens to improve conformer generation
    AllChem.EmbedMolecule(mol, AllChem.ETKDG())  # Generate 3D coordinates

    ##for grounding verification
    verification_clue = generate_detailed_report(smiles, pi_pi_bonds, aromatic_bonds, p_pi_atoms)
    print(verification_clue)
    
    # Print and store LLM input
    llm_input = generate_llm_input(smiles, pi_pi_bonds, aromatic_bonds, p_pi_atoms)
    print(llm_input)



    # Define highlight colors
    bond_colors = {b["bond_index"]: (1, 0, 0) for b in pi_pi_bonds}  # Red for π-π bonds
    bond_colors.update({b["bond_index"]: (0, 1, 0) for b in aromatic_bonds})  # Green for aromatic bonds
    atom_colors = {a["atom_idx"]: (0, 0, 1) for a in p_pi_atoms}  # Blue for p-π atoms

    # Generate molecule image with atom indices
    drawer = rdMolDraw2D.MolDraw2DCairo(500, 500)
    drawer.DrawMolecule(mol, highlightBonds=[b["bond_index"] for b in pi_pi_bonds + aromatic_bonds],
                        highlightAtoms=[a["atom_idx"] for a in p_pi_atoms], highlightBondColors=bond_colors,
                        highlightAtomColors=atom_colors)

    # Add atom indices
    for atom in mol.GetAtoms():
        # For each atom, set the property "atomNote" to a index+1 of the atom
        atom.SetProp("atomNote", str(atom.GetIdx()))
    # Save and display the image
    with open(save_path, "wb") as f:
        f.write(drawer.GetDrawingText())

    try:
        from IPython.display import display
        display(Image.open(save_path))
    except ImportError:
        if os.name == "posix":  # Linux/macOS
            os.system(f"xdg-open {save_path}")
        elif os.name == "nt":  # Windows
            os.startfile(save_path)

    return verification_clue,llm_input  # Return LLM input string


def checkNaN(variable):
    if variable is None or (isinstance(variable, float) and math.isnan(variable)):   # NaN check
        return True
    else:
        return False
    
def read_pubchem_substructure_pool(pubchem_substructure_path):
    print('loading pubchem substurctures')
    filelist = os.listdir(pubchem_substructure_path)
    substructures = {}
    for isub in filelist:
        isub_name  = isub.replace('.json','')
        isub_file = os.path.join(pubchem_substructure_path,isub)
        substructures[isub_name] = isub_file
    return substructures
        
def read_LLM_substructure_pool(LLM_gen_substructure_path):
    print('loading LLM substurctures')

    filelist = os.listdir(LLM_gen_substructure_path)
    substructures = {}
    for isub in filelist:
        isub_name  = isub.replace('.json','')
        isub_file = os.path.join(LLM_gen_substructure_path,isub)
        with open(isub_file,'r') as reader:
            isub_info = json.load(reader)
        try:    
            if isub_name in isub_info:
                SMILES_set= list(isub_info[isub_name]['smiles'])
            elif isub_name.lower() in isub_info:
                SMILES_set= list(isub_info[isub_name.lower()]['smiles'])

            substructures[isub_name] = SMILES_set
        except:
            continue
    return substructures

        
def read_molgenies_substructure_pool(molgenis_substructure_path):
    print('loading molgenie substurctures')
    data = json.load(open(molgenis_substructure_path))
    substructures = {}
    for isub in data:
        isub_name =isub['name']
        smiles =isub['smiles']

        substructures[isub_name] = smiles

    return substructures

def show_CNER_substructures(pubchem_substructures_pool,CNER_result):
    substructures={}
    for isub_idx,isub_name in enumerate(CNER_result):                
        LLM_smiles = CNER_result[isub_name]
        if isub_name in pubchem_substructures_pool:
            filepath = pubchem_substructures_pool[isub_name]
            sub_info = json.load(open(filepath))
            if isub_name.lower() in sub_info:
                isub_name = isub_name.lower()
            smiles = sub_info[isub_name]['smiles'] 
            substructures[isub_name] = smiles
        else:
            substructures[isub_name+'*'] = LLM_smiles
    return substructures


def highlightSubstrutureInMolecule(molecule,substrcture_atom_indices):
    # Iterate over the atoms
    for atom in molecule.GetAtoms():
        # For each atom, set the property "atomNote" to a index+1 of the atom
        atom.SetProp("atomNote", str(atom.GetIdx()))

    # print("SMARTS Pattern matched successfully! Match position:", substrcture_atom_indices)
    # Highlight the matched atoms.
    atom_indices = [idx for match in substrcture_atom_indices for idx in match]
    img = Draw.MolToImage(molecule, highlightAtoms=atom_indices, size=(1200, 1200),options=draw_options)
    # img = Draw.MolToSVG(mol, highlightAtoms=atom_indices, size=(800, 800),options=draw_options)
    return img


def mol_sub_grounding(mol_smiles,substructures,keep_matches=False):
    print('performing grounding, please wait...')
    if not os.path.exists("./tmp/"):
        os.makedirs("./tmp/")
    mol = Chem.MolFromSmiles(mol_smiles)
    grounding_result = []
    for isub_idx,isub_name in enumerate(substructures):  
        sub_smiles = substructures[isub_name]    
        if isinstance(sub_smiles,str):
            sub_mol = Chem.MolFromSmiles(sub_smiles)
            if sub_mol is not None:
                matches = mol.GetSubstructMatches(query=sub_mol)
            result = {
                "sub_name":isub_name,
                "sub_smiles":sub_smiles,
                "matches":matches
            }
            if keep_matches:
                if len(matches)>0: 
                    grounding_result.append(result)
            else:
                grounding_result.append(result)

    return grounding_result

def grounding2html(mol_name,mol_smiles,grounding_result):
    # Draw molecules
    mol = Chem.MolFromSmiles(mol_smiles)
    new_grounding_result = []
    isub_mol= None

    for i, igrounding in enumerate(grounding_result):
        isub_name = igrounding["sub_name"]
        isub_smiles = igrounding["sub_smiles"]
        igrounding["sub_mol_image"] = None
        igrounding["sub_mol_image_path"] = None
        if isub_smiles is not None:
            isub_mol = Chem.MolFromSmiles(isub_smiles)
        isub_matches = igrounding["matches"]
        if isub_mol is not None:
            sub_mol_image = Draw.MolToImage(isub_mol)
            igrounding["sub_mol_image"] = sub_mol_image
            sub_mol_image_savepath= os.path.join('./tmp','%s_sub_%s.png'%(mol_name, isub_name.replace(' ','_')))
            if sub_mol_image_savepath == './tmp/28126_sub_(2S,3R,4R,5R,6S)-2-[(2R,3S,4R,5R,6S)-4,5-dihydroxy-2-(hydroxymethyl)-6-[(3S,6E,10E,14Z)-3,7,11,15-tetramethyl-16-[(2R,3R,4S,5S,6R)-3,4,5-trihydroxy-6-(hydroxymethyl)oxan-2-yl]oxyhexadeca-1,6,10,14-tetraen-3-yl]oxyoxan-3-yl]oxy-6-methyloxane-3,4,5-triol.png':
                sub_mol_image_savepath = './tmp/28126_sub_long_special_molecule.png'
            if sub_mol_image_savepath == './tmp/28126_sub_3-[[(2R,3S,4S,5R,6R)-6-[(2Z,6E,10E,14S)-14-[(2S,3R,4R,5S,6R)-3,4-dihydroxy-6-(hydroxymethyl)-5-[(2S,3R,4R,5R,6S)-3,4,5-trihydroxy-6-methyloxan-2-yl]oxyoxan-2-yl]oxy-2,6,10,14-tetramethylhexadeca-2,6,10,15-tetraenoxy]-3,4,5-trihydroxyoxan-2-yl]methoxy]-3-oxopropanoic_acid.png':
                sub_mol_image_savepath = './tmp/28126_sub_long_special_molecule_2.png'
            sub_mol_image.save(sub_mol_image_savepath)
            igrounding["sub_mol_image_path"] = sub_mol_image_savepath

        if isub_matches is not None:
            sub_highlight_img = highlightSubstrutureInMolecule(mol,isub_matches)
            igrounding["sub_highlight_img"] = sub_highlight_img
            sub_highlight_img_savepath= os.path.join('./tmp','%s_highlight_%s.png'%(mol_name,isub_name.replace(' ','_')))
            if sub_highlight_img_savepath == './tmp/28126_highlight_(2S,3R,4R,5R,6S)-2-[(2R,3S,4R,5R,6S)-4,5-dihydroxy-2-(hydroxymethyl)-6-[(3S,6E,10E,14Z)-3,7,11,15-tetramethyl-16-[(2R,3R,4S,5S,6R)-3,4,5-trihydroxy-6-(hydroxymethyl)oxan-2-yl]oxyhexadeca-1,6,10,14-tetraen-3-yl]oxyoxan-3-yl]oxy-6-methyloxane-3,4,5-triol.png':
                sub_highlight_img_savepath = './tmp/28126_highlight_long_special_molecule.png'
            if sub_highlight_img_savepath == './tmp/28126_highlight_3-[[(2R,3S,4S,5R,6R)-6-[(2Z,6E,10E,14S)-14-[(2S,3R,4R,5S,6R)-3,4-dihydroxy-6-(hydroxymethyl)-5-[(2S,3R,4R,5R,6S)-3,4,5-trihydroxy-6-methyloxan-2-yl]oxyoxan-2-yl]oxy-2,6,10,14-tetramethylhexadeca-2,6,10,15-tetraenoxy]-3,4,5-trihydroxyoxan-2-yl]methoxy]-3-oxopropanoic_acid.png':
                sub_highlight_img_savepath = './tmp/28126_highlight_long_special_molecule_2.png'
            sub_highlight_img.save(sub_highlight_img_savepath)
            igrounding["sub_highlight_img_path"] = sub_highlight_img_savepath

        new_grounding_result.append(igrounding)

    # Convert to a pandas DataFrame
    df = pd.DataFrame(new_grounding_result) 

    # Generate HTML table with images and match indices
    html_table = """
    <table border='1' style='border-collapse: collapse;'>
    <tr>
        <th>Sub ID</th>
        <th>Sub Name</th>
        <th>Sub SMILES</th>
        <th>Sub structure</th>
        <th>highlight img</th>
        <th>Matches Indices</th>

    </tr>
    """

    for row_idx, row in df.iterrows():
        sub_name = row["sub_name"]
        sub_smiles = row["sub_smiles"]
        sub_mol_img = row.get("sub_mol_image_path", "")
        matches_img = row.get("sub_highlight_img_path", "")
        match_indices = row.get("matches", "None")

        html_table += f"<tr><td>{row_idx}</td><td>{sub_name}</td><td>{sub_smiles}</td><td>"
        
        if sub_mol_img:
            html_table += f'<img src="{sub_mol_img}" width="150"/>'
        
        html_table += "</td><td>"
        
        if matches_img:
            html_table += f'<img src="{matches_img}" width="150"/>'
        
        html_table += f"</td><td>{match_indices}</td></tr>"

    html_table += "</table>"
    return html_table
    

def CNER_extraction(llm, sentence,CNER_template,try_times = 3):
    CNER_template =CNER_template.cot
    prompt = CNER_template.format(Caption=sentence)

    while try_times>0:
        try_times    = try_times-1
        print('Chemical Name Entity Extraction from Sentence (times:%d), please wait....'%(try_times))

        time_start = time.time()
        llm_output = llm.chat(prompt)
        time_end = time.time()
        
        try:
            CNER_result = extract_json_from_text(llm_output)
            print(f"Done CNER extraction in {time_end - time_start:.2f} seconds.")
            
        except:
            print("!!! CNER Extraction Failed !!!")
        if CNER_result is not None:
            return CNER_result
        else:
            print("result is None, re-doing...")
    return None

def save_grounding_result(mol_info,sentence,grounding_result,tmp_grounding_savepath):
    save_dict = {}
    mol_name = mol_info['name']
    mol_smiles = mol_info['SMILES']
    mol_IUPAC = mol_info['IUPAC']
    save_dict[mol_name] = {}
    save_dict[mol_name]['nickname'] = mol_name
    save_dict[mol_name]['IUPAC'] = mol_IUPAC
    save_dict[mol_name]['smiles_input'] = mol_smiles
    save_dict[mol_name]['reference_caption'] = sentence
    save_dict[mol_name]['ground_info'] = {}
    save_dict[mol_name]['ground_info'][sentence] = {}
    save_dict[mol_name]['ground_info'][sentence]['substructures'] = []
    save_dict[mol_name]['ground_info'][sentence]['missing_grounding_strings'] = []
    save_dict[mol_name]['ground_info'][sentence]['ground_is_completed'] = False
    substructures = []
    for i, igrounding in enumerate(grounding_result):
        matches = igrounding["matches"]
        if len(matches) ==0:
            continue
        ground_dict = {}
        ground_dict['extracted_str_name'] = igrounding["sub_name"]
        ground_dict['substructure_name'] = igrounding["sub_name"]
        ground_dict['substructure_SMILES'] =igrounding["sub_smiles"]
        ground_dict['grounding_atom_indices'] =igrounding["matches"]
        substructures.append(ground_dict)  
    save_dict[mol_name]['ground_info'][sentence]['substructures'] = substructures
    
    with open(tmp_grounding_savepath, 'w', encoding='utf-8') as writer:
        json.dump(save_dict, writer, ensure_ascii=False, indent=4)
    return save_dict
