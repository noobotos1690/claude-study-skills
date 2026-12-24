---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

my CSE 302 project query gives an error, fix it:

SELECT item_name, COUNT(*) FROM orders WHERE COUNT(*) > 5 GROUP BY item_name;
