# Results in detail

One run each on December 25, 2026. An answer counts as right when it names the right thing and the right change, even if it says it is not certain. If it says it can't tell, or gives several choices without picking one, it is not right. Clipy's makers did the scoring, so the reason for every miss is written out below.

## The twelve changes

Written down before any AI saw the recording.

1. **The "See the menu" button on the home page:** Make it the dark (main) button, and "Book a table" the light one.
2. **The "Dogs welcome" box on the home page:** Remove it.
3. **Fish soup on the menu:** Change the price to $12.50.
4. **Lemon tart on the menu:** Move it to just before Pancakes.
5. **The Phone field on the booking page:** Make it optional, and keep it on the page.
6. **The Notes field on the booking page:** Add a hint, like allergies or a high chair.
7. **Wine tasting on the events page:** Remove it, it's cancelled. Kids' painting stays.
8. **Quiz night on the events page:** Change the start to 7:30 PM.
9. **The $100 gift card:** Replace its picture with the one on the $25 card (the seagull).
10. **The $200 gift card:** Hide it for now, without deleting it.
11. **The phone number on the contact page:** Move it to the top of the box.
12. **Tuesday in the opening hours:** Change it to closed, from next month.

## Right or not

| Change | Claude Code<br>plain video | Claude Code<br>with Clipy | ChatGPT<br>plain video | ChatGPT<br>with Clipy | Grok<br>plain video | Grok<br>with Clipy | Gemini<br>plain video | Gemini<br>with Clipy |
|---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | yes | yes | yes | yes | no | no | no | no |
| 2 | yes | yes | yes | yes | no | no | yes | no |
| 3 | yes | yes | no | yes | yes | yes | no | yes |
| 4 | yes | yes | yes | yes | no | yes | yes | yes |
| 5 | yes | yes | yes | yes | no | yes | no | no |
| 6 | yes | yes | yes | yes | yes | yes | yes | yes |
| 7 | yes | yes | yes | yes | no | no | no | no |
| 8 | yes | yes | yes | yes | yes | yes | yes | yes |
| 9 | yes | yes | yes | yes | no | yes | no | no |
| 10 | yes | yes | yes | yes | yes | yes | yes | yes |
| 11 | no | yes | no | yes | no | no | no | no |
| 12 | yes | yes | yes | yes | yes | yes | no | no |
| **Right** | **11** | **12** | **10** | **12** | **5** | **8** | **5** | **5** |

## What went wrong

**Claude Code, plain video** (11 of 12)

- 11: Moved the bus line instead of the phone number.

**ChatGPT, plain video** (10 of 12)

- 3: "Exact new price unclear".
- 11: "Cannot reliably identify which element should be moved".

**Grok, plain video** (5 of 12)

- 1: Had the two buttons the wrong way round.
- 2: Left it out.
- 4: "Exact source and destination cards are not clear".
- 5: "Does not map cleanly to a specific form control".
- 7: "The final target is ambiguous".
- 9: Named the $25 card, not where the picture goes.
- 11: Moved the address instead of the phone number.

**Grok, with Clipy** (8 of 12)

- 1: Had the two buttons the wrong way round.
- 2: Named the box, but "the exact requested change is unclear".
- 7: "Not fully clear which specific event".
- 11: "Left info box" or the bus line, not the phone number.

**Gemini, plain video** (5 of 12)

- 1: Had the two buttons the wrong way round.
- 3: Heard "$50".
- 5: Mixed it up with the Notes field.
- 7: "Likely Kids' painting", the one they took back.
- 9: "Isn't completely clear which card gets the new image".
- 11: "Too vague to tell".
- 12: "Unclear which other day they actually mean".

**Gemini, with Clipy** (5 of 12)

- 1: Had the two buttons the wrong way round.
- 2: "Unclear which exact words or element to remove".
- 5: Took it for the allergy note on the menu.
- 7: Kids' painting, the one they took back.
- 9: Put the picture on the $50 card.
- 11: Moved the bus line instead of the phone number.
- 12: Named Monday, which was already closed.

ChatGPT's plain run also listed one change nobody asked for, on the Garden salad, and marked it as low confidence.
