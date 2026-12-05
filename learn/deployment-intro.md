# Where DIA runs

You only need one picture: the website receives the question, a separate worker investigates it, and the website shows the answer. Teams and ServiceNow are other ways to send a question to the same service.

## The pieces in everyday language

- **Portal:** the website you open. In Azure it is called dia-demo-web.
- **Worker:** the program that carries out an investigation. Azure starts an execution of job-dia-worker for the work.
- **AI:** helps read the question, choose checks and review an answer. These roles do not each need their own website or server.
- **Data connections:** let permitted queries reach the databases and Power BI models.
- **Saved progress and evidence:** let DIA show what happened and explain where its answer came from.
- **Teams bot and ServiceNow connector:** pass questions and results between those products and DIA.

## Which version should I follow?

Follow the numbered lessons and use Next. They teach the responsibilities and code flow. You do not need to choose a software version to learn them.

The live portal uses the earlier Behind the scenes display. A newer display exists in staging, which means a separate copy used for checking a change before giving it to normal users. That is a deployment difference, not a second learning path. The exact versions are in the optional details below.

## What we know works

The 4 December audit confirmed which portal copy serves users and verified that a saved worker execution had succeeded. Its saved answer explained a difference between report and source totals. Earlier tests also recorded the channel integrations returning results.

These observations are dated. We did not run a new ticket or retest every connection during the audit. A completed worker does not prove its answer is correct; the saved review can still identify a missing citation or another concern.

## What you can say in a presentation

DIA runs as a website plus a separate investigation worker in Azure. Teams and ServiceNow use the same service. AI proposes checks; code controls what is allowed and saves the evidence. I can show a recorded successful run, while being clear about what has not been retested today.
