---
description: "Force a specific KF mode for the next interaction. Usage: /kf-mode [mode-name]"
allowed_args: [builder, critic, debugger, strategist, synthesizer, expert, calibrator, coordinator, navigator]
---

Force the next interaction to use the specified mode, bypassing normal routing. Useful for testing mode behavior or when the user knows which mode they want.

$ARGUMENTS contains the mode name. Delegate to @$ARGUMENTS for the user's next message.
