# Reference implementations

PremiumUIComponents.tsx (React Native / Expo) and PremiumUIComponents.swift
(SwiftUI): reference components from Rick's Dec 3 email #3, implementing three
prestige patterns:

- RollingDigitWheel: monospaced tabular digits, no horizontal jitter on update
- ServiceRecoveryAlert: 1-tap service recovery (peak-end rule)
- ReversibleActionButton: 4-state destructive action with undo toast
- TactileButtonStyle (Swift only): dampened press feedback

Known fidelity gap: the tsx RollingDigitWheel animates a scale pulse on the
whole digit container; true per-digit rolling columns exist only in the Swift
version. Treat the Swift file as the behavioral reference and port the column
animation when generating React Native output.
