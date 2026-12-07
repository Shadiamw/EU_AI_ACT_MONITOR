# Article check (Q-12): Articles 73 and 3(49) against the report template

Performed by an AI agent (the Part 4 agent), not by a person. The Part 3 agent confirms it in
row REQ-12 ARTICLES of the results table in `docs/manual_checks_phase5.md`.

- **Source:** Regulation (EU) 2024/1689, Official Journal text on EUR-Lex,
  <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401689>.
- **Read on:** 6 December 2026.
- **Compared with:** `app/report_template.py` (field names and labels), `app/deadlines.py` (time
  limits), `app/events.py` (the four harm fields) and `docs/contract/phase5/report.schema.json`.
- **Scope:** Article 3, point (49), points (a) to (d), and Article 73. Names and time limits
  only, as Rule 7 of Part 4 asks. Whether a report would be usable as an actual regulatory
  submission is a judgment this file does not make.

"Matching" means the name or number is the same as the Act's. "Differing" means it is not, with
the difference stated.

| # | Item | The Act says | The service has | Result |
| --- | --- | --- | --- | --- |
| 1 | Art. 3(49)(a) | "the death of a person, or serious harm to a person's health" | Harm field `health_safety_harm`; template options "Death" and "Harm to a person’s health" | Matching |
| 2 | Art. 3(49)(b) | "a serious and irreversible disruption of the management or operation of critical infrastructure" | Harm field `critical_infrastructure_disruption`; template options "Disruption of the management of critical infrastructure" and "Disruption of the operation of critical infrastructure" | Matching |
| 3 | Art. 3(49)(c) | "the infringement of obligations under Union law intended to protect fundamental rights" | Harm field `fundamental_rights_infringement`; template option "Infringement of obligations under Union law intended to protect fundamental rights" | Matching |
| 4 | Art. 3(49)(d) | "serious harm to property or the environment" | Harm field `property_environmental_damage`; template options "Harm to property" and "Harm to environment" | Matching |
| 5 | The qualifiers "serious" (a, d) and "serious and irreversible" (b) | Part of the definition | Not part of any field name, label or the schema. The reviewer's confirmation of the harm fields is where a judgment would be recorded | Differing |
| 6 | Art. 73(2): general limit | Not later than 15 days | Tier `OTHER_SERIOUS`, 15 days (`TIER_DAYS`) | Matching |
| 7 | Art. 73(3): widespread infringement or Art. 3(49)(b) | Not later than 2 days | Tier `CRITICAL_INFRASTRUCTURE_OR_WIDESPREAD`, 2 days | Matching |
| 8 | Art. 73(4): death | Not later than 10 days | Tier `DEATH`, 10 days | Matching |
| 9 | When the period starts | After the provider "becomes aware of the serious incident"; 73(2) also "immediately after the provider has established a causal link" | The deadline runs from the reviewer's assignment of the tier (`assigned_at`), not from detection or awareness | Differing |
| 10 | Kind of days | "days" | `calendar_days` by default; `working_days` is a setting. Working days make a deadline longer than the Act's number of days | Matching for the default, differing if `working_days` is set |
| 11 | Art. 73(5): initial incomplete report, then a complete one | Allowed | Submission kinds `INITIAL` and `FOLLOW_UP`; report types "Initial", "Follow up", "Combined initial and final", "Final (Reportable incident)" | Matching |
| 12 | Art. 73(1): report to the market surveillance authorities of the Member State where the incident occurred | An obligation of the provider | The service records a manual submission and sends nothing. Template fields 1.1 and 1.1 a (the authority and its name) are `not_available`, and 1.1 b (its reference number) is `requires_reviewer_input` | Differing |
| 13 | Report names the instrument | Regulation (EU) 2024/1689, Articles 73 and 3(49) | `regulation.instrument` "Regulation (EU) 2024/1689", `reporting_article` "Article 73", `serious_incident_definition` "Article 3(49)" in the schema | Matching |
| 14 | Reporting window in the report | 2, 10 or 15 days | `regulation.reporting_window_days` is 2, 10, 15 or null (null for a closure of a non-serious event) | Matching |

Rows 5, 9, 10 and 12 are known differences, not defects found by this check. Rows 9 and 10 are
what the deadline anchor question (Q-5) asks the other team about. The service does not claim
that a report assembled by it satisfies Article 73 without the reviewer's judgment.
