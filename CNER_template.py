cot="""
Task: Identify Substructures from a given caption, Extract Relevant Sentences, and Transform to SMILES
Description
1.	Sentence Extraction: Identify sentences that describe molecular substructures from the given multi-sentence caption.
2.	Substructure Named Entity Recognition (NER): Extract substructure entities from the identified sentences.
3.	SMILES Transformation: Convert each identified substructure into its corresponding SMILES representation.
Example:
Input:
Caption: "The molecule features a complex structure with two benzene rings and a thiophene ring. Thiadiazolopyridine exhibits aromaticity, granting it high chemical stability."
Output:
```json
{{
    "benzene": "c1ccccc1",
    "thiophene": "c1ccsc1",
    "thiadiazolopyridine": "C1=CC=NC2=NSN=C12"
}}

## Your Task
Input:
Caption: {Caption}
Output: 
"""