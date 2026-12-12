# Start here

DIA investigates questions about report numbers. It reads the question, identifies the report calculation and compares relevant observations. An AI model proposes reads and explanations. Python code controls what can run and checks the proposed answer. DIA reports a finding or explains what it could not establish.

This guide is for a product owner who knows SQL, DAX and Power BI but has only basic Python knowledge. Read the chapters in numbered order. There is nothing to install, run or type: the author performs the checks and explains the observed results.

![The whole system](img/whole-system.svg)

| Box | What it means |
| --- | --- |
| Channels | The portal, Teams, ServiceNow and API accept the question. |
| Web app | The front door checks access and saves the request. |
| Worker | A job performs one investigation attempt. |
| AI model | A remote model proposes the next action. |
| Read gate | Code checks and dispatches permitted reads. |
| Practice data | The synthetic source, lake layers and semantic model answer reads. |
| Evidence | Saved observations give the answer something to cite. |
| Checks | Code and an AI reviewer assess the draft. |
| Delivery | The original channel receives the result. |

The next chapter explains those parts. Chapter 02 follows the new live ticket. Chapter 03 examines saved run `20a34202`, which needed a correction before delivery. Later chapters explain planning, protections, information sent to the model and the small amount of Python needed to recognize the files.

This is a guide to recorded behavior, not a promise that every possible question will resolve. A Run trace is a saved record of actions, not the AI's hidden reasoning. Missing observations are called **not recorded**.

---

[Next: The big picture →](01-the-big-picture.md)
