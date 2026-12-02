# Measure-bound display correction ? 2026-12-02

Saved cloud case DIA-2866a815 was inspected without rerunning it. The final capture SHA-256 is `54863458d20121cc53ea74b2c1207ca91af1287180d1d89a49a8edeb7cb115e6`.

The engine delivered the correct AS DESIGNED explanation: 92 receipt units / 149 units = 0.6174496644295302, versus 6 / 9 movements. The second query returned the fraction as a decimal string. The UI instead selected Handled Quantity first, copied 149 to the visual, and removed decimal-containing sentences. The sentence regex also truncated the ticket heading at 0.62.

Display-only correction: follow the visual's native measure edge; choose that exact result column, including decimal strings and BLANK. Do not substitute a supporting measure when binding is ambiguous or missing. Drawer measures keep their own values. Decimal-safe sentence splitting and evidence-backed rounding preserve the original answer; explicit ratios in an answer are accepted only when both operands are in the saved evidence. No new answer is generated, and unsupported numeric statements remain omitted.

Regression coverage includes the saved two-query ratio evidence, supporting measures, ambiguous/missing outputs, BLANK, decimal headings and unsupported numbers. Engine, prompts, evaluator, worker images, captures and verdicts are unchanged. No AI calls or new estate reads were made. The previous pending activity-clock regression is included in the web qualification.

Focused validation: 118 demo tests passed. A mocked browser run of the saved ticket-8 projection checks the answer, heading, ratio boxes and drawer without an AI call. Screenshots: `.local/demo-kit/ui-screens-v5/ratio/ticket8-answer.png` and `ticket8-drawer.png`. The exact saved answer is retained, not rewritten.

Final source: `3f71a94499e3651706accd619ca215858060c753`. Full suite and eight shards: workflow46932344966. Web build46932344180 passed; candidate digest `sha256:298f32ef7652fd1c99b3d4b5b5317c01e018164d75a819ec68b8118c7f96033e`. All 51 saved browser replays passed with raw result equality and no JavaScript errors. All eight image shards passed. Full suite PASS: 6,364 passed, 63 skipped, zero failures/errors (287.144 seconds). Deployed web revision `dia-demo-web--0000010` is Healthy; `/v1/health` returns ready=true. The in-container v4.js SHA-256 equals the committed asset: `0cf8a30d39016b2a9bf59a9972a419edbc03ac3ded023a1d25bc25d2ab983fc6` (local checkout uses CRLF; committed/deployed bytes use LF). The durable admission table was empty immediately before deployment. Only the web image was updated.

Reopen or refresh the existing ticket8 case; no new submission or AI charge is needed. PR441 remains draft into demo-kit; no merge.
