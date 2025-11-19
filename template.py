cot = """## **Substructure-Based Molecular Caption Generation**

## Objective:  
You are a chemical expert. Given a molecule in SMILES and IUPAC format, generate a well-structured caption that strictly describes its molecular framework, key substructures, and bonding characteristics. The caption must adhere to the following guidelines.

### 1. Structural Component  
Based on the IUPAC, Identify key subcomponents that form the whole molecule.  
### 2. Structural Arrangement & Conjugation Analysis  
Describe how these substructures are arranged and connected (e.g., directly attached, functionally integrated, or fused).  
### 3. Stereochemistry & Structural Influence  
Specify key substructures and their impact on conformation and function.  
### 4. Summary of Structural Effects on Molecular Properties  
Explain how the overall structure influences molecular behavior, including:  
- Electronic properties (e.g., charge transport, electron delocalization).  
- Chemical reactivity (e.g., nucleophilicity, electrophilicity, hydrogen bonding potential).  
- Physical properties (e.g., solubility, melting point, hydrophobicity).  
---

## Example Caption Based on Input Structure
Input:
IUPAC: 5-(4'-Dodecyl-5'-(6-(3-dodecyl-5-methylthiophen-2-yl)benzo[1,2-d:4,5-d']bis(thiazole)-2-yl)-3-(2-octyldodecyl)-[2,2'-bithiophen]-5-yl)-10-(5-methyl-4-(2-octyldodecyl)thiophen-2-yl)naphtho[1,2-c:5,6-c']bis([1,2,5]thiadiazole)
SMILES: CC(S1)=C(CC(CCCCCCCC)CCCCCCCCCC)C=C1C2=CC3=C(C4=NSN=C42)C=C(C5=CC(CC(CCCCCCCCCC)CCCCCCCC)=C(C6=CC(CCCCCCCCCCCC)=C(C7=NC8=CC9=C(N=C(C%10=C(CCCCCCCCCCCC)C=C(C)S%10)S9)C=C8S7)S6)S5)C%11=NSN=C3%11
Output:
```json
{{"caption":"The molecule features eleven aromatic and heteroaromatic rings, including four thiophene rings, two benzothiadiazole units, and one benzobis(thiazole) unit, forming an extensively conjugated and aromatic system. The naphtho[1,2-c:5,6-c']bis([1,2,5]thiadiazole) core provides a rigid and planar π-conjugated backbone, enhancing electronic properties. The functional groups include long alkyl chains, which improve solubility in organic solvents, and sulfur-nitrogen heterocycles, which enhance electron density distribution. The benzothiadiazole rings exhibit aromaticity, with π-electrons delocalized across the rings, ensuring chemical stability. 
"}}
```

## Output Format Requirement  
You should output the json block only as shown below.
```json
{{"caption":"XXXX"}}
```

## Your Task

Input:
IUPAC: {IUPAC}
SMILES: {SMILES}
Output: """

# Fewshot Examples used in the templates
# - CHEBI:232998    (2,5-Dimethyl-4-oxofuran-3-yl) hydrogen sulfate
    # A simple molecule with one ring and small substructures
# - CHEBI:232969    2-(2-butoxyethoxy)acetic acid
    # A molecule conformed with a chain structure
# - CHEBI:232992    [2-acetyloxy-4-[5-acetyloxy-8,8-dimethyl-6-(3-methylbut-2-enyl)-4-oxopyrano[2,3-h]chromen-3-yl]phenyl] acetate
    # A complex molecule with multiple substructures and many rings

# ins1_structure = """Given a molecule in IUPAC format, identify the key substructures (subcomponents) which formats the molecule. Separate the substructures with a comma and do not provide any additional information except for the subcomponents.

# Example:
# IUPAC: (2,5-Dimethyl-4-oxofuran-3-yl) hydrogen sulfate
# Substructures: furan ring, methyl groups, ketone group, hydrogen sulfate group

# IUPAC: 2-(2-butoxyethoxy)acetic acid
# Substructures: carboxylic acid group, ether linkages, diethylene glycol chain, butoxy group

# IUPAC: [2-acetyloxy-4-[5-acetyloxy-8,8-dimethyl-6-(3-methylbut-2-enyl)-4-oxopyrano[2,3-h]chromen-3-yl]phenyl] acetate
# Substructures: phenyl ring, acetate groups, pyrano[2,3-h]chromene, methyl groups, 3-methylbut-2-enyl group, ketone group

# IUPAC: {IUPAC}
# Substructures: """