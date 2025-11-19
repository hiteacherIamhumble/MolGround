cot="""Given a molecular IUPAC name, I have the following IUPAC name, please break it down into the following components:
1. Root Name: Identify the longest continuous carbon chain or main structure.
2. Suffix: Identify the highest-priority functional group and its corresponding suffix.
3. Prefixes: Identify any substituents or additional functional groups and their positions.
4. Locants: Explain the numbering system used in this name.
5. Final Structural Interpretation: Provide a brief summary of the molecular structure, explicitly mentioning the main structure (Root Name), suffix (functional group), and prefixes (substituents).

Output:
Show the chain of thought and output the Final Structural Interpretation in a json format shown in below
```json
{{"Interpretation":"XXXX"}}

Example Use Case:
Input:
IUPAC: (2S,3S,4S,5S,6R)-6-(hydroxymethyl)-3-[(2S,3S,4R,5R)-3,4,5-trihydroxyoxan-2-yl]oxyoxane-2,4,5-triol
Ouput:
```json
{{"The molecule consists of a six-membered oxane (pyranose) ring as the main structure. The highest-priority functional group is a triol (-triol) indicating three hydroxyl (-OH) groups at positions 2, 4, and 5. Additional substituents include a hydroxymethyl (-CH₂OH) at position 6 and a second oxane ring (glycosidic linkage) at position 3. "}}

## Your Task

Input:
IUPAC: {IUPAC}
Output: 
"""