Run the KF usage statistics report and display the output verbatim.

```bash
python3 ~/.claude/hooks/kf-stats.py
```

If the user passes `--days N`, forward it:
```bash
python3 ~/.claude/hooks/kf-stats.py --days N
```

If the script is missing, say: "kf-stats.py not deployed — recompile KF with the latest core."
If the log is empty, say: "No usage data yet. The kf-route.py hook logs one entry per request once active."

Do not interpret, summarize, or comment on the output — just print it as-is.
