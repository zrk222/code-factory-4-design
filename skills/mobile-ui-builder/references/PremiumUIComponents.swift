//
// PremiumUIComponents.swift
// Production-Ready SwiftUI Components for Premium Mobile UI
// Grounded in "The Psychology of Premium Apps" & Prestige Design Laws
//

import SwiftUI
import Combine

// MARK: - 1. ROLLING TABULAR DIGIT WHEEL
/// A tabular monospaced digit counter that animates individual digits vertically
/// without causing horizontal UI jitter or layout shifts.
public struct RollingDigitWheel: View {
    let value: Double
    let formatter: NumberFormatter
    
    public init(value: Double, currencyCode: String = "USD") {
        self.value = value
        let fmt = NumberFormatter()
        fmt.numberStyle = .currency
        fmt.currencyCode = currencyCode
        fmt.maximumFractionDigits = 2
        fmt.minimumFractionDigits = 2
        self.formatter = fmt
    }
    
    private var formattedString: String {
        formatter.string(from: NSNumber(value: value)) ?? String(format: "%.2f", value)
    }
    
    public var body: some View {
        HStack(spacing: 0) {
            ForEach(Array(formattedString.enumerated()), id: \.offset) { index, character in
                if let digit = Int(String(character)) {
                    SingleDigitColumn(digit: digit)
                } else {
                    Text(String(character))
                        .font(.system(.title, design: .monospaced))
                        .fontWeight(.bold)
                }
            }
        }
        .contentTransition(.numericText())
    }
}

private struct SingleDigitColumn: View {
    let digit: Int
    
    var body: some View {
        Text("\(digit)")
            .font(.system(.title, design: .monospaced))
            .fontWeight(.bold)
            .monospacedDigit()
            .transition(.asymmetric(
                insertion: .move(edge: .bottom).combined(with: .opacity),
                removal: .move(edge: .top).combined(with: .opacity)
            ))
            .id("digit-\(digit)")
            .animation(.spring(response: 0.35, dampingFraction: 0.8), value: digit)
    }
}

// MARK: - 2. 1-TAP SERVICE RECOVERY ALERT (PEAK-END RULE)
/// Transforms worst-case API/Network failures into trust-building delight
/// by providing explicit diagnostic clarity and a 1-tap recovery hook.
public struct ServiceRecoveryAlert: View {
    let title: String
    let message: String
    let errorCode: String
    let onRetry: () -> Void
    
    @State private var isRetrying: Bool = false
    
    public init(
        title: String = "Sync Interrupted",
        message: String = "Network latency peak detected while updating vault balance.",
        errorCode: String = "HTTP 504 / LATENCY_TIMEOUT",
        onRetry: @escaping () -> Void
    ) {
        self.title = title
        self.message = message
        self.errorCode = errorCode
        self.onRetry = onRetry
    }
    
    public var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            HStack {
                Image(systemName: "exclamationmark.triangle.fill")
                    .foregroundColor(.orange)
                    .font(.headline)
                
                Text(title)
                    .font(.headline)
                    .foregroundColor(.primary)
                
                Spacer()
                
                Text(errorCode)
                    .font(.caption2)
                    .fontDesign(.monospaced)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(Color.orange.opacity(0.15))
                    .cornerRadius(6)
            }
            
            Text(message)
                .font(.subheadline)
                .foregroundColor(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            
            Button(action: {
                isRetrying = true
                UIImpactFeedbackGenerator(style: .medium).impactOccurred()
                onRetry()
                DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) {
                    isRetrying = false
                }
            }) {
                HStack {
                    if isRetrying {
                        ProgressView()
                            .progressViewStyle(CircularProgressViewStyle(tint: .white))
                            .scaleEffect(0.8)
                    } else {
                        Image(systemName: "arrow.clockwise")
                    }
                    Text(isRetrying ? "Re-syncing Connection..." : "1-Tap Re-sync Connection")
                        .fontWeight(.semibold)
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 12)
                .background(Color.accentColor)
                .foregroundColor(.white)
                .cornerRadius(10)
            }
            .disabled(isRetrying)
            .buttonStyle(TactileButtonStyle())
        }
        .padding(16)
        .background(Color(uiColor: .secondarySystemBackground))
        .cornerRadius(16)
        .overlay(
            RoundedRectangle(cornerRadius: 16)
                .stroke(Color.orange.opacity(0.3), lineWidth: 1)
        )
    }
}

// MARK: - 3. 4-STATE INTERACTIVE BUTTON WITH REVERSIBILITY UNDO TOAST
/// Implements 4-state completeness (Idle, Progress, Success, Error)
/// and a mandatory 5-second Undo Toast for destructive actions.
public enum ActionState {
    case idle, inProgress, success, error(String)
}

public struct ReversibleActionButton: View {
    let title: String
    let destructiveTitle: String
    let onExecute: () -> Void
    
    @State private var state: ActionState = .idle
    @State private var showUndoToast: Bool = false
    @State private var undoCountdown: Int = 5
    @State private var timer: Timer?
    
    public init(
        title: String = "Execute Transfer",
        destructiveTitle: String = "Delete Workspace",
        onExecute: @escaping () -> Void
    ) {
        self.title = title
        self.destructiveTitle = destructiveTitle
        self.onExecute = onExecute
    }
    
    public var body: some View {
        VStack(spacing: 12) {
            // Main Interactive Action Button (4-State)
            Button(action: handleAction) {
                HStack(spacing: 8) {
                    switch state {
                    case .idle:
                        Text(title)
                            .fontWeight(.semibold)
                    case .inProgress:
                        ProgressView()
                            .progressViewStyle(CircularProgressViewStyle(tint: .white))
                        Text("Processing...")
                            .fontWeight(.semibold)
                    case .success:
                        Image(systemName: "checkmark.circle.fill")
                        Text("Completed")
                            .fontWeight(.semibold)
                    case .error(let msg):
                        Image(systemName: "xmark.circle.fill")
                        Text(msg)
                            .fontWeight(.semibold)
                    }
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 14)
                .background(buttonBackgroundColor)
                .foregroundColor(.white)
                .cornerRadius(12)
            }
            .disabled(state == .inProgress)
            .buttonStyle(TactileButtonStyle())
            
            // Destructive Action with Undo Toast
            Button(action: startDestructiveActionWithUndo) {
                Text(destructiveTitle)
                    .font(.subheadline)
                    .foregroundColor(.red)
            }
            
            if showUndoToast {
                HStack {
                    Text("Workspace deleted. Undo available (\(undoCountdown)s)")
                        .font(.caption)
                        .foregroundColor(.white)
                    Spacer()
                    Button("Undo") {
                        cancelDestructiveAction()
                    }
                    .font(.caption)
                    .fontWeight(.bold)
                    .foregroundColor(.yellow)
                }
                .padding(.horizontal, 14)
                .padding(.vertical, 10)
                .background(Color.black.opacity(0.85))
                .cornerRadius(8)
                .transition(.move(edge: .bottom).combined(with: .opacity))
            }
        }
    }
    
    private var buttonBackgroundColor: Color {
        switch state {
        case .idle: return .blue
        case .inProgress: return .blue.opacity(0.7)
        case .success: return .green
        case .error: return .red
        }
    }
    
    private func handleAction() {
        state = .inProgress
        UIImpactFeedbackGenerator(style: .medium).impactOccurred()
        
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) {
            state = .success
            UINotificationFeedbackGenerator().notificationOccurred(.success)
            onExecute()
            
            DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) {
                state = .idle
            }
        }
    }
    
    private func startDestructiveActionWithUndo() {
        showUndoToast = true
        undoCountdown = 5
        UIImpactFeedbackGenerator(style: .heavy).impactOccurred()
        
        timer?.invalidate()
        timer = Timer.scheduledTimer(withTimeInterval: 1.0, repeats: true) { _ in
            if undoCountdown > 1 {
                undoCountdown -= 1
            } else {
                showUndoToast = false
                timer?.invalidate()
                onExecute() // Permanent execution after grace period
            }
        }
    }
    
    private func cancelDestructiveAction() {
        timer?.invalidate()
        showUndoToast = false
        UINotificationFeedbackGenerator().notificationOccurred(.warning)
    }
}

// MARK: - TACTILE BUTTON STYLE
public struct TactileButtonStyle: ButtonStyle {
    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.96 : 1.0)
            .opacity(configuration.isPressed ? 0.9 : 1.0)
            .animation(.easeOut(duration: 0.15), value: configuration.isPressed)
    }
}
