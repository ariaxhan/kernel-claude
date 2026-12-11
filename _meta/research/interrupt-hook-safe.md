# Why an Interrupt hook is safe where Stop/SessionEnd were not

Stop/SessionEnd autopush hooks were removed (issues #193, #200; codex-stop-sessionend-autopush.md)
because downstream work (autopush, test gates) depended on the hook finishing, and Codex clamped
or hung it. Interrupt hooks cannot block; exit code and output are ignored, so nothing waits on
them. capture-interrupt.sh only appends one line to _meta/.interrupts.log (no network, no git,
always exit 0). session-start.sh surfaces the last three entries, giving I0.13 its external trigger.
Matcher is user|session; system is skipped. Limitation: payload shape verified from docs, not from a live interrupt in the runner lane.
