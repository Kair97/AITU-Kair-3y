# SVV Assignment 1 – Defence notes (short)

## The 30-second story
- A 7-day booking was rejected. R2 says 1–7 days **inclusive**, so 7 must be approved.
- I ran `evaluate_booking(True,7,0,1)` → `(False, 'INVALID_DURATION')`. Reproduced.
- Cause: line 12 `requested_days >= 7` → should be `> 7`.
- Decision: **proceed with conditions** (fix F1, ask the product owner about stock code F3, desk checks loan limit until F2 fixed).

## My findings (know these by heart)
| ID | Where | Problem | Fix |
|---|---|---|---|
| F1 | line 12 | `>= 7` rejects 7 days (R2) | `> 7` |
| F2 | line 15 | `> 2` lets a user with 2 loans get a 3rd (R4 says "two or more") | `>= 2` |
| F3 | R3 + code vs contract | code returns `OUT_OF_STOCK`, caller only knows `NO_STOCK` → generic message | product owner decides the name |
| F4 | R6 | "most helpful reason" is not defined; code uses fixed order account→duration→limit→stock | PO question + proposal |
| F5 | R5 | "quickly", "peak", "priority" not measurable; no priority input | ask for a number |
| F6 | line 7 | `loan_days` never used (Ruff F841) | delete |
| F7 | line 18 + contract | `== 0` trusts "non-negative"; −1 would be approved | `< 1` |

## Risks (L × I)
- RK1 7-day rejected: 3×3 = **9** (top)
- RK2 third loan approved: 2×3 = **6** (2nd: wins tie, harms **another** student, can't be undone)
- RK3 generic no-stock message: 3×2 = 6 (decision still correct, only info lost)
- RK4 R5 speed untestable: 2×2 = 4
- RK5 unhelpful reason when several rules apply: 2×1 = 2

## Overlap example (Q1)
`(True, 5, 2, 0)` → R3 and R4 both apply.
Line 9 pass → line 12 pass → line 15 `2 > 2` False (F2!) → line 18 `0 == 0` True → returns `OUT_OF_STOCK`.
Caller doesn't recognise it → **generic message** (predicted from contract, not observed).

## Ruff (static analysis)
- `python -m ruff check --isolated --select F841 booking.py` → F841 at `booking.py:7:5`.
- I checked: `loan_days` is never read → true positive. It proves only "unused variable", nothing about correctness.
- Ruff **can't** find F1: `>= 7` is valid code. It would need the requirement (range 1–7) as an assert/contract or tests.

## Key terms (Level A)
- **Verification** = does it match the spec? (code vs R2). **Validation** = does it meet the real need? (student can book a week).
- **Error → defect → failure**: developer misreads "inclusive" → `>= 7` in code → 7-day booking rejected.
- **Boundary value**: test 0, 1, 7, 8. Only 7 shows the bug.
- **Static** = without running (review, Ruff). **Dynamic** = running it (my E1/E2 runs).
- **Expected vs actual**: I wrote the expected result *before* running.

## Level C: "new fact, what changes?" (practice answers)
- *"Many pilot students already have 2 loans."* → F2 hits often, manual check unreliable → **hold** until F2 fixed and tested.
- *"Contract is outdated, caller already knows OUT_OF_STOCK."* → F3 disappears; I'd spend the PO question on R6 (order of reasons).
- *"The F1 fix failed the boundary test."* → **hold**, the reported failure is not fixed.
- *"Product owner says R2 means max 6 days."* → code is right, R2 text is wrong; update R2, F1 becomes a requirement defect, not code.
- *"Out of stock happens rarely."* → RK3 likelihood drops 3→1, score 2; RK2 clearly second.
- Always finish with: **what still needs checking** = real caller behaviour was predicted, not observed.
