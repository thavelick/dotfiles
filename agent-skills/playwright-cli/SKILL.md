---
name: playwright-cli
description: Drive a headless browser from the shell with playwright-cli, in a session no other agent shares. Use whenever you check a web page or UI by hand — open it, click through, read text, take a screenshot.
---

`playwright-cli` drives a headless Chrome from Bash, one command per step. If it is not on PATH, run `npx -y @playwright/cli@latest` in its place.

## Your own session

Session names are global to the machine: two agents on one name drive one browser and share its cookies. Pick a name no one else will pick, such as `<task>-<4 random chars>`, and pass `-s=<name>` on every command. Shell variables do not survive between Bash calls, so write the name out each time.

Each session starts with empty cookies and storage. Sign in inside your session.

## The loop

```sh
playwright-cli -s=<name> open http://localhost:3000/settings
playwright-cli -s=<name> snapshot                 # page tree with element refs
playwright-cli -s=<name> fill <ref> "new name"
playwright-cli -s=<name> click <ref>
playwright-cli -s=<name> snapshot                 # look again after every action
playwright-cli -s=<name> --raw eval "document.body.innerText"
playwright-cli -s=<name> screenshot
```

`playwright-cli --help` lists the rest.

## Clean up

Close your own session when you finish: `playwright-cli -s=<name> close`. `close-all` and `kill-all` close every agent's browser, so leave them alone.

Each command writes snapshot and log files to `./.playwright-cli/` in the current directory. The global gitignore covers it; inside a repo, `trashit` the folder when you finish.
