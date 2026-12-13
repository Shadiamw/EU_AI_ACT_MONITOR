Reading applied: a row marked Differing passes when the difference is real and its quoted text matches the source.

Source, supplied by the requester on 13 December 2026: `source-article73.txt` (attached file,
Article 73) and `source-article3-49.txt` (Article 3 point 49, pasted into the chat by the
requester and saved to a file by the AI agent). Every quoted phrase in rows 1 to 4, 9 and 10, and
the three time limits, were checked against these two files by script and were found.
An earlier draft of this comparison used the text on a EUR-Lex tab the requester had opened.

Result: pass (14 of 14 rows).

Compared with `docs/evidence/article_check.md` and the code on `main` at 79016a9 (no change
under `app/` since 83071fc).

| Row | Result | Reason |
| --- | --- | --- |
| 1 | pass | Quote matches 3(49)(a); health_safety_harm, "Death" and "Harm to a person’s health" exist. |
| 2 | pass | Quote matches 3(49)(b); the harm field and both disruption options exist. |
| 3 | pass | Quote matches 3(49)(c); the harm field and option exist. |
| 4 | pass | Quote matches 3(49)(d); property_environmental_damage and both options exist. |
| 5 | pass | Differing is real: "serious" and "serious and irreversible" are not in the harm field names or options. |
| 6 | pass | 73(2) says not later than 15 days; OTHER_SERIOUS is 15. |
| 7 | pass | 73(3) says not later than two days; the tier is 2. |
| 8 | pass | 73(4) says not later than 10 days; DEATH is 10. |
| 9 | pass | Differing is real: the Act counts from awareness; the code counts from the first disposition's assigned_at. Quotes match 73(2). |
| 10 | pass | The Act says "days"; the default is calendar_days and working_days is a setting. |
| 11 | pass | 73(5) allows an incomplete initial report; INITIAL, FOLLOW_UP and the four report types exist. |
| 12 | pass | Differing is real: 73(1) requires reporting to the authority; template 1.1 and 1.1 a are not_available, 1.1 b requires_reviewer_input. No code found that sends a report. |
| 13 | pass | The schema fixes the instrument, Article 73 and Article 3(49). |
| 14 | pass | The schema allows 2, 10, 15 or null. |
