# Reflection

## What AI did well - Fast topic recognition on clear headlines: Accurately categorized straightforward news headlines with clear domain keywords (such as finance, technology, sports, or policy) into the expected topic labels.
Consistent output formatting: Followed prompt instructions and schema/label rules reliably when given a clear list of allowed categories and concise examples.
Helpful drafting and boilerplate speed: Quickly generated starter categorization prompts, test cases, and batch-processing logic so I could focus on refining edge cases.

## Where AI failed - Ambiguous or overlapping headlines: Struggled on headlines that span two categories at once (for example, an AI chip policy bill or a sports broadcast deal), sometimes picking a label based on a minor keyword rather than the main story.
Sarcasm, metaphors, and clickbait: Occasionally took figurative or sensational phrasing literally instead of classifying the underlying subject.
Edge-case format slips: When fed noisy or multi-line inputs, it occasionally added extra commentary or drifted slightly from exact category naming unless constrained tightly.

## What I will do differently - Define crisp category boundaries and tie-breakers: Write explicit inclusion/exclusion rules for overlapping topics and add a fallback/uncertain label instead of forcing a guess.
Build a small labeled test set first: Test tricky, ambiguous, and figurative headlines before scaling up so accuracy is measured rather than assumed.
Enforce strict output validation: Use low temperature, structured outputs/JSON parsing, and defensive validation checks so downstream code never breaks on unexpected responses.
