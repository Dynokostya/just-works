# Writing the walkthrough

The reader is a business person who will not open the product while reading: a stakeholder, a seller, a program manager, an executive. They want to know what the feature does for them, where it is, and how far they can trust its numbers. The document explains; it does not teach clicks.

## Cover

The first page carries, in this order:

- **Title** in the reader's words, naming the feature or outcome, not an internal codename or ticket.
- **Kicker**, date and version, and the confidentiality marking ("Internal" when the screenshots show real customer data).
- **Intro**: one or two short paragraphs saying what the feature does for the reader and what the document covers.
- **Terms**: only the terms the document uses and the reader may not know, each defined in one plain sentence (ARR, contract, renewal). Leave out terms every reader already uses.
- **About the screenshots**: which record they show and the date of the data, for example "Northwind Traders, the renewal project, with CRM data as of 30 June 2026."
- **Contents**: section number, title, and where it is in the app.

## Section anatomy

Every section has the same parts in the same order, so the reader learns the pattern once:

1. **Heading**: the section number and a title naming what the reader gets from the screen ("CRM figures in the quote"), front-loaded with the meaningful words.
2. **Where**: the navigation path in the app's own labels, for example "Reports → Renewals, Upcoming tab".
3. **Lead** (optional): one sentence with the section's main point.
4. **Screenshot**: cropped to the region that matters, with numbered markers, an alt text and a short caption. Name the record or state shown when it matters ("Northwind's row is outlined").
5. **On the screen**: one item per marker, in marker order. Each item names the element in the app's label, in bold, then says what it shows in a few words: "**Next renewal**: the earliest end date of an active contract." Use the app's labels so the reader can find them; never refer to a marker's colour or position.
6. **Points**: three to six short statements of fact about how the screen works: where the data comes from, how a number is calculated, what updates it, who can change it, what happens when something is missing. Write each as a fact in the present tense ("Harbor never overwrites a value a person typed."), not as a question, an instruction or a talking point.

A section that explains a calculation adds a small table with one worked example taken from the screenshot's own numbers, and states the data source and its date.

Aim for 50 to 150 words of text per section outside tables. When a section needs more, split the screen into two sections with the same number.

## Facts and numbers

- Each point states something the code, the documentation or the data confirms; the evidence is an F-n row in NOTES.md, not part of the document.
- Give a figure with its source and date ("as of 30 June 2026"), and keep the screenshot's spelling of amounts ($2.40M, $851,200) so the reader can match text to image.
- When two screens show different figures for the same name, say which question each answers ("$2.40M is the whole account; $0.85M is the renewal project's part").
- Describe what exists today. Planned work, known bugs and open questions go to NOTES.md, and the finish stage reports them to the user.

## Plain language

The reader has not seen the code, the tickets or your notes, and may read in a second language. Judge every name and sentence by what that reader knows.

- **One name for each thing.** Pick one term and repeat it; a synonym reads as a new thing. Use the app's own labels for screen elements.
- **Full words.** Define a term the reader may not know in one plain sentence at first use, built from words they already know, or put it in the cover glossary. Write a full name instead of an abbreviation unless every reader already uses the short form (ARR, ID).
- **Literal claims.** Say what a thing is, where its data comes from and what it is used for. Replace a figure of speech with the plain word, and a slogan or a two-clause motto with the claim behind it.
- **Name who acts.** "An admin approves the link", not "the link gets approved". "Harbor copies the data" is fine for what the system does.
- **State the real claim.** Write "Harbor never overwrites a value a person typed", not "The CRM does not get the last word. Harbor never overwrites…". Keep a contrast only when it corrects a belief the reader actually holds.
- **Real scope.** Use "never", "always" or "every" only for rules with no exception; otherwise state the scope ("for renewal projects", "while a link is uncertain").
- **Start with the content.** Skip sentences that announce what follows ("The following points matter") and closing lines that repeat the paragraph.
- **Each point once.** Say a fact in the section where it applies, and point back to it from elsewhere ("section 4 explains the difference").
- **Whole sentences.** Lists, table cells and labels may be fragments; prose may not. Keep a qualifier that carries a real condition or limit, and drop hedges and intensifiers that add none.
- **Examples labelled.** Present an invented case as an example ("For example, a client with …"); the running example record is real, so its figures come from the screenshots.

Before the final build, read the document once as its reader would, top to bottom, and fix every place where that reader would ask "what is this?", "who does that?" or "where does this number come from?".

## What stays out

The document is shown to its readers as it is, so it carries no presenter notes, no "say this" lines, no click-by-click instructions, no known issues, no ticket keys, no file paths or code names, and no backend detail beyond one sentence where the data comes from. Text that only the presenter needs goes to the user in chat.
