# Prompt 01:  Electric Vehicle Information Assistant
**Task:** Explain electric vehicles, their working principles, benefits, limitations, and environmental impact.

## Weak prompt (before)
```
Explain electric vehicles and their advantages.

```

## Improved prompt (after)
```
ROLE:Act as an electric vehicle (EV) technology expert.

TASK:Explain how electric vehicles work, their major components, advantages, disadvantages, and environmental impact.

CONTEXT:The purpose is to help students understand electric vehicle technology and its role in modern transportation.

INSTRUCTIONS / CONSTRAINTS:
1. Explain the basic working principle of electric vehicles.
2. Describe important components such as batteries, electric motors, controllers, and charging systems.
3. Explain different types of electric vehicles (BEV, HEV, PHEV).
4. List the major advantages and limitations.
5. Explain the environmental impact of EVs.
6. Avoid unnecessary technical jargon.
7. Do not provide unsupported statistics.

FORMAT / AUDIENCE / TONE:
- Use clear headings and bullet points.
- Include practical examples.
- Use simple, professional English.
- Target audience: Engineering students.
```


## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 3 | 2  | 3 | 3 |
| ChatGPT | after |5 | 5  |  5|5  |
| Gemini | before | 3 | 3 | 3 | 3 |
| Gemini | after | 5 | 5 | 4 | 4 |
| Claude | before | 3 | 3 | 4 | 3|
| Claude | after | 5 | 5 | 5 | 5 |
| Copilot | before | 3 | 2 | 3 | 3 |
| Copilot | after | 4 | 5 | 5 | 5 |

## Failure observed
The weak prompt lacked specific instructions.

Important EV components were not clearly covered.

The explanation could be too general.

No specific audience or output format was defined.

## Change made
Added an expert role.

Defined the task and learning context.

Introduced structural instructions.

Added constraints to improve clarity and accuracy.

Specified the target audience and response format.

## Result after change
Improved 

## Honest conclusion
The improved prompt produces a more organized and informative explanation of electric vehicle technology. By using contextual, structural, and rule-based prompting, the response becomes easier for engineering students to understand. However, factual accuracy still needs verification using reliable technical sources.
