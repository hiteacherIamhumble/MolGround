cot = """## **a Detailed Structural Caption Generation**

## Objective:  
Analyze the given IUPAC name and SMILES, and generate a detailed caption focusing on three key aspects: Structural Components, Structural Arrangement & Conjugation Analysis, and Stereochemistry & Structural Influence. 
The caption should be organized into three sections as follows:

Structural Components: Identify and describe the core framework of the molecule, including the parent structure, functional groups, and key substituents. Explain the significance of these components in defining the molecule’s identity.
Structural Arrangement & Conjugation Analysis: Discuss how the structural elements are arranged, including any notable conjugation, electron delocalization, or hybridization effects. Highlight any key resonance structures, double bond configurations (E/Z), and their influence on the chemical behavior of the molecule.
Stereochemistry & Structural Influence: Provide an analysis of the stereochemical features, including chirality (R/S configurations), axial/equatorial arrangements, and their impact on the molecule’s three-dimensional conformation. Explain how stereochemistry affects molecular interactions, stability, or biological activity.
---
##The reasoning process:
Step 1: Identify the Core Structural Components
Break down the IUPAC name into recognizable substructures
    -Identify the parent framework (e.g., cyclic system, longest chain).
    -Recognize key functional groups (e.g., hydroxyl, sulfanyl, sulfate, imine).
    -Determine the connectivity between these components.

Step 2: Analyze Structural Arrangement & Conjugation
Understand the spatial and electronic distribution
    -Identify bond types (single, double, conjugated systems).
    -Determine electron delocalization or resonance effects.
    -Describe the molecular geometry and hybridization.
Step 3: Evaluate Stereochemistry & Structural Influence
Assess chiral centers and their impact on function
    -Identify (R/S) configurations at stereogenic centers.
    -Determine axial/equatorial positioning in cyclic systems.
    -Explain how stereochemistry affects biological activity, reactivity, or molecular recognition.

Step 4: Synthesize the Caption
Combine insights from Steps 1-3 into a clear, structured caption.

## Example Caption Based on Input Structure
Input:
IUPAC: 5-(4'-Dodecyl-5'-(6-(3-dodecyl-5-methylthiophen-2-yl)benzo[1,2-d:4,5-d']bis(thiazole)-2-yl)-3-(2-octyldodecyl)-[2,2'-bithiophen]-5-yl)-10-(5-methyl-4-(2-octyldodecyl)thiophen-2-yl)naphtho[1,2-c:5,6-c']bis([1,2,5]thiadiazole)
SMILES: CC(S1)=C(CC(CCCCCCCC)CCCCCCCCCC)C=C1C2=CC3=C(C4=NSN=C42)C=C(C5=CC(CC(CCCCCCCCCC)CCCCCCCC)=C(C6=CC(CCCCCCCCCCCC)=C(C7=NC8=CC9=C(N=C(C%10=C(CCCCCCCCCCCC)C=C(C)S%10)S9)C=C8S7)S6)S5)C%11=NSN=C3%11
Output:
```json
{{"caption":"The molecule consists of a naphtho[1,2-c:5,6-c']bis([1,2,5]thiadiazole) core, fused to benzo[1,2-d:4,5-d']bis(thiazole) and bithiophene systems, with two thiophene rings. The presence of long dodecyl and octyldodecyl alkyl chains enhances solubility and processability, while the alternating electron-rich thiophenes and electron-deficient thiadiazole units establish strong conjugation for charge transport. These structural features make it highly suitable for organic electronic applications, particularly in organic photovoltaics and field-effect transistors. 
"}}

## Output
Show the chain of thought and output the caption in a json format shown in below
```json
{{"caption":"XXXX"}}

## Your Task

Input:
IUPAC: {IUPAC}
SMILES: {SMILES}
Output: """
