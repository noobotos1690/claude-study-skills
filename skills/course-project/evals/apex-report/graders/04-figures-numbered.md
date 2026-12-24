---
type: regex
pattern: '^(?=[\s\S]*Figure 1:)(?=[\s\S]*Figure 2:)[\s\S]*Table \d+: [^\n]*test'
flags: i
target: { source: file, path: report.md }
weight: 1
---
