# Measure-bound display correction ? 2026-12-02

Saved cloud case DIA-2866a815 was inspected without rerunning it. The final capture SHA-256 is `54863458d20121cc53ea74b2c1207ca91af1287180d1d89a49a8edeb7cb115e6`.

The engine delivered the correct AS DESIGNED explanation: 92 receipt units / 149 units = 0.6174496644295302, versus 6 / 9 movements. The second query returned the fraction as a decimal string. The UI instead selected Handled Quantity first, copied 149 to the visual, and removed decimal-containing sentences. The sentence regex also truncated the ticket heading at 0.62.

Display-only correction: follow the visual's native measure edge; choose that exact result column, including decimal strings and BLANK. Do not substitute a supporting measure when binding is ambiguous or missing. Drawer measures keep their own values. Decimal-safe sentence splitting and evidence-backed rounding preserve the original answer; explicit ratios in an answer are accepted only when both operands are in the saved evidence. No new answer is generated, and unsupported numeric statements remain omitted.

Regression coverage includes the saved two-query ratio evidence, supporting measures, ambiguous/missing outputs, BLANK, decimal headings and unsupported numbers. Engine, prompts, evaluator, worker images, captures and verdicts are unchanged. No AI calls or new estate reads were made. The previous pending activity-clock regression is included in the web qualification.

Qualification and deployment results will be appended after completion.
