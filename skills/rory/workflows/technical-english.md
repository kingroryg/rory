# Simplified Technical English

Use [ASD-STE100, Issue 9](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf) for all technical plans and documents. Apply these rules to each technical section in a mixed document. Keep the agreed voice for the other sections.

## Before you write

1. Identify the reader, the task and the expected result.
2. Separate the instructions from the descriptions.
3. Identify the terms, facts and conditions that must stay the same.
4. Keep each required heading, task number, checkbox, field and status value in its specified format.

Preserve code, commands, API identifiers, paths, link targets, data, quotations and exact system messages. Do not change a value, unit, time limit or comparison. Keep the difference between a requirement, an option and a recommendation. Keep the difference between an expected result and a test result.

## Select the words

Use the dictionary in Part 2 of the standard. Check the meaning, part of speech and permitted forms of each word. Use the project glossary for technical names and actions that meet the criteria in Part 1, section 1. Do not use a project term to avoid a dictionary restriction.

- Use one term for each item. Repeat the term if a pronoun can refer to two items.
- Use the same spelling as the product for each name. Use American spelling for other words unless the project specifies a different convention.
- Use a short noun group. Limit new noun groups to three words. Keep an established longer technical name in full.
- Use a verb for the action. Do not use a technical noun as a verb. Avoid phrasal verbs, idioms and slang.
- Use simple present, past or future forms. Use the imperative for commands. Use the infinitive where necessary.
- Use a past participle as an adjective. Restrict words with the suffix `-ing` to permitted technical terms and their modifiers.
- Include the necessary articles and connecting words. Do not use contractions or semicolons.

If available, use the local standard at `$RORY_STE_PDF` or `~/.cache/rory/references/ASD-STE100_ISSUE9.pdf`. Otherwise, consult the official link above. Use a PDF reader to find the dictionary entries. With Poppler, use the command below. Search its output locally. A dictionary check does not start a research workflow.

```sh
pdftotext -layout "${RORY_STE_PDF:-$HOME/.cache/rory/references/ASD-STE100_ISSUE9.pdf}" -
```

Check the entry in Part 2. A word in an example or in the change history can have a different use. Do not send project text to an external service.

## Write the procedure

- Use a maximum of **20 words** in each sentence. Use active commands.
- Give one instruction in each sentence. Combine actions only if they must occur at the same time.
- If a condition controls an action, put the condition first. Put a comma between the condition and the command.
- Put the steps in the order of use. Give the expected result separately. Include the applicable stop conditions and recovery steps.
- Put each safety instruction before the related step. Keep the applicable warning or caution label. Give the necessary action and the possible consequence.
- Use a note only for information. Put each required action in a step.

### Example

1. Run `python3 -m unittest`.
2. If a test fails, stop the release.
3. Record the name of each failed test.

## Write the description

Use a maximum of **25 words** in each sentence. Give one subject in each sentence. Use a maximum of **six sentences** in each paragraph. Keep one topic in each paragraph.

Name the person or component that does the work. Use the passive form only if the actor is unknown. Give the general information before the details. Use a list for a complex set of conditions.

### Example

The client sends a request to the server. The server returns `HTTP 429` if the client exceeds the limit. The `Retry-After` header gives the minimum delay before the next request.

## Check the final text

1. Check each procedure and description separately. Use the applicable command below for each block of prose.
2. If a file contains both types, supply each block through standard input. Omit the file argument.
3. Check the results against section 8 of the standard. The script gives estimates for word counts.
4. Correct each confirmed error. Repeat the checks after each change.
5. Compare the text with the source. Check the terms, technical facts, protected text and document structure again.
6. For a review request, report the findings. Do not edit the source without permission.

```sh
python3 "$R/scripts/ste.py" procedure "$procedure_file"
python3 "$R/scripts/ste.py" description "$description_file"
```

The script checks length, contractions and semicolons. It cannot verify vocabulary, grammar, meaning or the correct sequence of actions. Count each item in a vertical list separately. Check the special counts for names, labels, quotations, parentheses, units and compound terms.

If the script is unavailable, do these checks manually. If a dictionary check is incomplete, identify that limit in the handoff. Do not claim full compliance from a script result. Keep the checks outside the requested document.
