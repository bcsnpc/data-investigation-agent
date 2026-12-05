# DIA Learn private hosting

Production: https://dia-learn.vercel.app

Account: cbusa2025-5184. Team: cbusa2025-5184s-projects (Hobby).
Project: dia-learn / prj_rXeerQne49FKDOL7jFLhQRBYGWgS. No Git integration, custom domain, paid add-on, Azure or other Vercel project changes.

## Build and deploy

From the repository root:

```powershell
.local\llm-env\Scripts\python.exe learn/build.py
.local\llm-env\Scripts\python.exe learn/vercel/prepare.py
node --test learn/vercel/test-auth.mjs
.local\llm-env\Scripts\python.exe learn/vercel/test-mobile.py
npx vercel deploy --target=preview --cwd learn/vercel --scope cbusa2025-5184s-projects
# After preview validation:
npx vercel deploy --prod --cwd learn/vercel --scope cbusa2025-5184s-projects
```

`prepare.py` copies the generated course to the function-only private bundle and adds Sign out. `public/` intentionally has no course assets. Middleware gates every path, and the content function independently validates the session. Its only readable file is the fixed private course path; request paths never become filesystem paths. Login and logout POSTs require same-origin Origin or, for browsers sending Origin:null with no-referrer, same-origin Fetch Metadata. Invalid or absent config fails closed.

## Credentials and rotation

Run `powershell.exe -ExecutionPolicy Bypass -File C:\temp\dia-r26-build\learn\vercel\set-credentials.ps1` yourself. It reads hidden password input twice, requires 12 characters, computes PBKDF2-SHA256 with 600,000 iterations and a random 32-byte salt, and generates a random 32-byte session key. No password is stored. Values go only through the CLI's stdin; process output is captured and discarded. The project ID is checked before entry. The hash, username and session key are sensitive environment entries scoped to Production and Preview.

Rerun the script and redeploy to rotate. The changed session key invalidates old cookies on the new deployment. Remove superseded deployments if immediate invalidation on every old deployment URL is required; their environment snapshots do not change on rotation. Managed-runtime immutable strings cannot be guaranteed securely erased; native BSTRs are zeroed and references released, with no plaintext files.

Sessions use HMAC-SHA256, signed issued-at time, a random nonce and a 30-day expiry. Cookie is __Host-prefixed, HttpOnly, Secure, SameSite=Lax and Path=/. Password hashes and signatures use fixed-work comparisons. Sign out clears the cookie via a same-origin POST.

Failed login responses wait at least 800ms and use one generic message. There is no reliable distributed per-IP rate limit without shared storage; the delay is not a substitute for one and parallel requests can bypass its throughput effect. Choose a long, unique password. No paid storage or rate-limit add-on was installed.

HTML and responses have private/no-store, noindex/nofollow and no-referrer headers. robots.txt is authenticated. Preview Standard Protection remains enabled in addition to the application login. No bypass token is embedded in course output or committed.

## Verification — 4 December 2026

- Local auth suite: 5 groups pass (all routes, invalid login/delay, valid login/cookie/sign-out, expired/future/tampered cookies, missing config, origin restrictions).
- HTTPS browser checks: 375x812, 414x896, 1366x768 pass with temporary local credentials. Mobile menu, outline, code containment, quizzes, login, secure cookie and logout checked.
- Existing 68-unit / 85-question browser suite passes; 4 course test groups pass, including all 68 labs and 68 exercises.
- Preview BBQmEKauU7RUxXspWLo3QYdrocPB: ten path checks pass using authenticated CLI access through platform protection, but without an application session.
- Production AVU9zbwUTauEvJGh2ftYjcg8DYiz: anonymous `/`, `/index.html`, `/dia-learn.html`, `/unit/01_01`, `/assets/app.js`, `/private/course.html`, `/api/site`, `/robots.txt`, `/random` return 303 to `/login`; `/login` returns only the login form. No course code/text appears. Invalid credentials return generic 401 after the delay.
- The first owner login was refused; a Windows stdin line-ending regression was identified and fixed (config only, never password trimming). Owner confirmed the course opens successfully after the fix; the password was never read by the implementation agent. Authenticated screenshots are from the identical local HTTPS handler, not a claimed production login.
- Initial CLI deployments unexpectedly targeted production on the new project. They had no credentials and failed closed; both were removed. The final production deployment occurred only after the owner confirmed credentials and the explicit preview passed.

Screenshots: `.local/learn/screens/mobile/` and `.local/learn/screens/vercel/`. The offline Downloads HTML is also updated.

Optional domain: no domain added. If approved later, add only the chosen `learn` subdomain to this project and use the exact DNS target Vercel reports at that time. Existing blog/domain records must remain untouched.

References: https://vercel.com/docs/routing-middleware/getting-started and https://vercel.com/docs/cli/env . Runtime/API readback and installed CLI help were used to validate deployment behavior.


## Dated Azure teaching update

The course now has an Azure deployment entry and inline unit links to a read-only audit taken 4 December 2026 at 23:25 CT. It distinguishes main traffic, staged revisions, actual worker executions, direct RBAC and historical acceptance evidence. No Azure mutations or live investigations were performed. See `learn/deployment.md` and its sanitized JSON snapshot.

### Plain-language course release

Course commit `7a50349e` published after local tests and ten protected-path preview checks. Preview: `dpl_FcQfTn1k4UMW4hGRxeAn77DoVgwu`; production: `dpl_8Mp98pi1wKmdHeeJ88hR9mqygv4L`, aliased to https://dia-learn.vercel.app. All ten production anonymous-path checks passed (nine redirects to login, login 200). Authentication code and credentials are unchanged; authenticated behavior was tested locally with temporary test credentials. Downloads copy matches the offline generated course.
