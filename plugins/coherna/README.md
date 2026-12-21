# Coherna

Connect your Coherna workspace to plan the day, look up a decision, read a discussion or draft a handover with links to the original records, and propose changes for a person to approve.

## Connect

Run these commands in Claude Code, then sign in to Coherna from `/mcp`.

```text
/plugin marketplace add gianlucamazza/coherna-plugins
/plugin install coherna@coherna-plugins
```

You need a Coherna account and membership in a workspace with external agents enabled. Connect the Coherna server through OAuth and select the intended workspace. Choose your personal identity for the skills. Confirm the permissions on the consent page. Never paste passwords or tokens into chat.

## Try a request

- What should I work on today? Show overdue tasks first.
- Why did we choose this supplier? Link the decision and alternatives.
- Summarize my unread mentions and cite the messages.
- Draft a handover for the project, including open questions and deadlines.
- Propose moving this task's due date to Friday.

Four skills only read records, including verified project memory and documents. The proposals skill needs **Read and propose** and submits a change only when you ask. An Owner or Admin who connects with **Read, propose and manage** can also ask it to prepare changes to the people of a project, invitations, AI functions, automation rules, teams, skills and signal rules; new and changed rules are saved as drafts, and each change is approved by a person in Coherna, and an invitation email leaves only after that approval. A person approves it in Coherna. A pending proposal leaves the underlying task unchanged. With an authorized external agent, reserving or releasing work changes availability immediately. Withdrawing a pending proposal also takes effect immediately. An authorized external agent can also answer a person who mentions it in a task or project discussion. That answer is posted at once, without approval and only once per message. It needs approval if it contains external links or sensitive personal data, or if some readers cannot see every project of the agent.

## Data and access

The assistant can receive accessible workspace content, including project discussions. Direct messages and attachment contents are excluded from discussion search. Review the selected identity and avoid sharing private records beyond their intended audience. To end access, revoke the connection in Coherna and disconnect it in your assistant.

[Setup and troubleshooting](https://coherna.gianlucamazza.it/en/help/mcp) · [Privacy](https://coherna.gianlucamazza.it/en/legal/privacy) · [Terms](https://coherna.gianlucamazza.it/en/legal/terms)

The skills and plugin configuration are available under the MIT license. The Coherna icon is excluded, with all rights reserved.
