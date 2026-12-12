# Page writing

Rules for every sentence the generator writes on a cheatsheet: leads, card summaries, flow and scenario prose, options, edge cases, and picker notes. Official names, commands, flags, file paths, and text quoted from the repo stay as they are.

This is a short, checkable list, written in our own words. It draws on two MIT-licensed skills we credit here; read them for the longer pattern notes:

- [antislop-copywriting](https://github.com/miqdadbadjuber/anti-slop/blob/main/skills/antislop-copywriting/SKILL.md) in miqdadbadjuber/anti-slop
- [better-writing](https://github.com/jakubkrehel/skills/tree/main/skills/better-writing) in jakubkrehel/skills

The machine check lives in `scripts/copy_lint.py`. `verify.py` always records hits. Pass `--slop-fail` to make a hit a verification failure (use this on new pages).

## Do

- Write each language in its own folder (`src/en/`, `src/id/`, `src/ru/` ...). Same facts in every one; translate the sense, not word by word.
- Full localization: summaries, when-to-use, prompts, example outputs, scenarios, steps, options and edge cases are all in the folder's language. Only code, CLI commands, flags, paths, skill and product names, and engineering terms stay in English. No quoted SKILL.md sentence in a non-English view.
- Prompts are copyable instructions a user would type, in the folder's language, naming the skill and a concrete target. Never a pasted doc paragraph. The `src` field still cites the file. verify.py fails a non-English view that still holds English prose.
- Prefer plain verbs: use, add, open, check, write, delete. Say "is" and "has" when that is what you mean.
- Be specific. Cite a real flag, file, count, or prompt from the docs. If the docs do not have a fact, say the locale's "README does not mention" text. Never invent a number, name, or quote.
- Address the reader as "you" / "kamu" in instructions. Do not write "the user" / "para pengguna" when you mean the reader.
- Cut words that do no work. Vary sentence length. End on the last concrete fact, not a wrap-up line.
- Buttons and CTAs start with a verb that names the action. Link text names the destination, never "click here" / "klik di sini".
- In errors or warnings, say what failed and what to do next. No "oops", no "successfully".

## Stand alone

- Describe this repo from its own README, docs and SKILL.md files only.
- Do not compare it with skills, bundles, or cheatsheets from another owner or repo. No "unlike X", "better than Y", "vs others", rankings, or borrowed numbers. Do not name another owner's skill as an alternative.
- Cross-references stay inside the repo: "See also" points at skills in this repo only.

## Do not

These are the tells that make generated copy sound like a model. Avoid the shape, not just the example words.

- Empty vocabulary: unlock, elevate, empower, delve, seamless, cutting-edge, revolutionary, game-changer, next-level, robust used as decoration, "testament", abstract "journey" or "landscape". Indonesian: memberdayakan, solusi komprehensif, mulus, terdepan, revolusioner, membuka potensi.
- Significance inflation and empty proof: "the future of", "a new era", "industry-leading", "trusted by thousands" with no named source. Indonesian: masa depan terlihat cerah, kelas dunia, dipercaya ribuan.
- Throat-clearing and fake intimacy: "let's dive in", "here's what you need to know", "let's be honest", "you might be wondering", "we've all been there", chatbot openers and closers ("I hope this helps", "let me know if you have any questions"). Indonesian: mari kita, berikut yang perlu kamu ketahui, jujur saja, kamu mungkin bertanya-tanya, semoga membantu, jika ada pertanyaan.
- Temporal runway: "in today's fast-paced world", "in an ever-evolving digital landscape". Indonesian: di era digital, di dunia yang semakin cepat, lanskap digital.
- Formula emphasis: "it's not just X, it's Y", "not only X but also Y", "whether you're a seasoned pro or just starting out", "the result?", "but that's not all", a stack of three matching fragments. Indonesian: bukan hanya X melainkan Y, baik kamu seorang, dan itu belum semua.
- Ceremonial verbs and vague counts: "serves as", "boasts", "conduct an analysis", "countless", "a myriad of", "a wide range of". Indonesian: berfungsi sebagai, tak terhitung, berbagai macam.
- Filler and hedges stacked together: "in order to", "due to the fact that", "it is important to note that", "could potentially possibly". Indonesian: sangat penting untuk dicatat, perlu dicatat bahwa.
- Fake-profound or recap closers: "read that again", "let that sink in", "in summary", "at the end of the day", "and that changes everything". Indonesian: pada intinya, secara keseluruhan, pada akhirnya, intinya adalah, mengubah segalanya.
- Em dashes, en dashes, "click here", "are you sure", and issue numbers written as `#445`.

A single everyday word is not a fail. Flag a hit when the phrase matches the list, or when several tells sit in the same paragraph. Do not flatten a precise technical word, and do not rewrite a phrase that is being quoted or named.

## Check

```
python3 scripts/copy_lint.py --root <out>
python3 scripts/verify.py --root <out> --cards N --lang <code> --slop-fail
```

`verify.py` also fails when the page has a comparison section (`#banding`).

Existing catalog pages were written before this check. They may still report hits. Do not mass-rewrite them until asked.
