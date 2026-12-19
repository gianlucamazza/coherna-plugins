# Coherna

Connect your Coherna workspace to plan the day, look up a decision, read a discussion or draft a handover with links to the original records, and propose changes for a person to approve.

## Connect

In Claude Code run `/plugin install coherna --marketplace gianlucamazza/coherna-plugins`.

You need a Coherna account and membership in a workspace with external agents enabled. Connect the Coherna server through OAuth and select the intended workspace. Choose your personal identity for the five skills. Confirm the permissions on the consent page. Never paste passwords or tokens into chat.

## Try a request

- What should I work on today? Show overdue tasks first.
- Why did we choose this supplier? Link the decision and alternatives.
- Summarize my unread mentions and cite the messages.
- Draft a handover for the project, including open questions and deadlines.
- Propose a task to review the launch checklist by Friday.

Four skills only read records. The proposals skill submits only the changes you ask for, with the **Read and propose** permission, and a person approves them in Coherna. A pending proposal leaves the underlying task unchanged. With an authorized external agent, reserving or releasing work changes availability immediately. Withdrawing a pending proposal also takes effect immediately.

## Data and access

The assistant can receive accessible workspace content, including project discussions. Direct messages and attachment contents are excluded from discussion search. Review the selected identity and avoid sharing private records beyond their intended audience. To end access, revoke the connection in Coherna and disconnect it in your assistant.

[Setup and troubleshooting](https://coherna.gianlucamazza.it/en/help/mcp) · [Privacy](https://coherna.gianlucamazza.it/en/legal/privacy) · [Terms](https://coherna.gianlucamazza.it/en/legal/terms)

The skills and plugin configuration are available under the MIT license. The Coherna icon is excluded, with all rights reserved.
