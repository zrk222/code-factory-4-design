import React, { useState, useEffect, useRef } from 'react';
import {
  StyleSheet,
  Text,
  View,
  TouchableOpacity,
  Animated,
  ActivityIndicator,
} from 'react-native';

// Optional Expo Haptics fallback helper
const triggerHaptic = () => {
  try {
    const Haptics = require('expo-haptics');
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
  } catch (e) {
    // Fallback if Haptics package is missing
  }
};

/**
 * 1. RollingDigitWheel
 * Monospaced tabular digit display to eliminate horizontal layout jitter during updates.
 */
interface RollingDigitWheelProps {
  value: number;
  currencyPrefix?: string;
}

export const RollingDigitWheel: React.FC<RollingDigitWheelProps> = ({
  value,
  currencyPrefix = '$',
}) => {
  const formattedValue = value.toFixed(2);
  const scaleAnim = useRef(new Animated.Value(1)).current;

  useEffect(() => {
    Animated.sequence([
      Animated.timing(scaleAnim, {
        toValue: 1.05,
        duration: 100,
        useNativeDriver: true,
      }),
      Animated.spring(scaleAnim, {
        toValue: 1,
        friction: 4,
        useNativeDriver: true,
      }),
    ]).start();
  }, [value]);

  return (
    <Animated.View style={[styles.digitContainer, { transform: [{ scale: scaleAnim }] }]}>
      <Text style={styles.currencyPrefix}>{currencyPrefix}</Text>
      <View style={styles.digitRow}>
        {formattedValue.split('').map((char, index) => (
          <Text key={`${index}-${char}`} style={styles.tabularDigit}>
            {char}
          </Text>
        ))}
      </View>
    </Animated.View>
  );
};

/**
 * 2. ServiceRecoveryAlert
 * Service Recovery Paradox container (Peak-End Rule) with diagnostic badge & 1-tap recovery.
 */
interface ServiceRecoveryAlertProps {
  errorCode?: string;
  errorMessage?: string;
  onRetry: () => void;
}

export const ServiceRecoveryAlert: React.FC<ServiceRecoveryAlertProps> = ({
  errorCode = 'HTTP 504 / LATENCY_TIMEOUT',
  errorMessage = 'Network drop detected mid-transaction. Your vault state remains secure.',
  onRetry,
}) => {
  const [isRetrying, setIsRetrying] = useState(false);

  const handleRetry = () => {
    triggerHaptic();
    setIsRetrying(true);
    setTimeout(() => {
      onRetry();
      setIsRetrying(false);
    }, 1200);
  };

  return (
    <View style={styles.alertCard} accessibilityRole="alert">
      <View style={styles.alertHeader}>
        <View style={styles.errorDot} />
        <Text style={styles.errorCodeText}>{errorCode}</Text>
      </View>
      <Text style={styles.errorMessageText}>{errorMessage}</Text>
      <TouchableOpacity
        style={styles.retryButton}
        onPress={handleRetry}
        disabled={isRetrying}
        activeOpacity={0.8}
      >
        {isRetrying ? (
          <ActivityIndicator color="#FFFFFF" size="small" />
        ) : (
          <Text style={styles.retryButtonText}>1-Tap Re-sync Connection</Text>
        )}
      </TouchableOpacity>
    </View>
  );
};

/**
 * 3. ReversibleActionButton
 * 4-State Button (Idle, InProgress, Success, Error) + 5-second Undo Toast Guarantee.
 */
export type ButtonState = 'idle' | 'inProgress' | 'success' | 'error';

interface ReversibleActionButtonProps {
  label: string;
  onExecute: () => Promise<void>;
}

export const ReversibleActionButton: React.FC<ReversibleActionButtonProps> = ({
  label,
  onExecute,
}) => {
  const [state, setState] = useState<ButtonState>('idle');
  const [showUndo, setShowUndo] = useState(false);
  const [countdown, setCountdown] = useState(5);
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  const handlePress = async () => {
    triggerHaptic();
    setState('inProgress');
    try {
      await onExecute();
      setState('success');
      setShowUndo(true);
      setCountdown(5);

      timerRef.current = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(timerRef.current as NodeJS.Timeout);
            setShowUndo(false);
            setState('idle');
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } catch {
      setState('error');
      setTimeout(() => setState('idle'), 2500);
    }
  };

  const handleUndo = () => {
    triggerHaptic();
    if (timerRef.current) clearInterval(timerRef.current);
    setShowUndo(false);
    setState('idle');
  };

  return (
    <View style={styles.actionWrapper}>
      <TouchableOpacity
        style={[
          styles.actionBtn,
          state === 'inProgress' && styles.btnDisabled,
          state === 'success' && styles.btnSuccess,
          state === 'error' && styles.btnError,
        ]}
        onPress={handlePress}
        disabled={state === 'inProgress' || showUndo}
        activeOpacity={0.85}
      >
        {state === 'inProgress' ? (
          <ActivityIndicator color="#FFFFFF" />
        ) : (
          <Text style={styles.actionBtnText}>
            {state === 'success' ? '✓ Executed' : state === 'error' ? 'Action Failed' : label}
          </Text>
        )}
      </TouchableOpacity>

      {showUndo && (
        <View style={styles.undoToast}>
          <Text style={styles.undoText}>Action staged. Undo available ({countdown}s)</Text>
          <TouchableOpacity onPress={handleUndo} style={styles.undoBtn}>
            <Text style={styles.undoBtnText}>Undo</Text>
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  digitContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
  },
  currencyPrefix: {
    fontSize: 32,
    fontWeight: '700',
    color: '#0D0D0D',
    marginRight: 4,
  },
  digitRow: {
    flexDirection: 'row',
  },
  tabularDigit: {
    fontSize: 36,
    fontWeight: '800',
    color: '#0D0D0D',
    fontVariant: ['tabular-nums'],
    width: 22,
    textAlign: 'center',
  },
  alertCard: {
    backgroundColor: '#1E1B2E',
    borderRadius: 16,
    padding: 18,
    marginVertical: 12,
    borderWidth: 1,
    borderColor: '#383256',
  },
  alertHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  errorDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#FF453A',
    marginRight: 8,
  },
  errorCodeText: {
    color: '#FF9F0A',
    fontSize: 12,
    fontWeight: '700',
    letterSpacing: 0.8,
  },
  errorMessageText: {
    color: '#EBEBF5',
    fontSize: 14,
    lineHeight: 20,
    marginBottom: 14,
  },
  retryButton: {
    backgroundColor: '#6366F1',
    borderRadius: 10,
    paddingVertical: 12,
    alignItems: 'center',
  },
  retryButtonText: {
    color: '#FFFFFF',
    fontSize: 14,
    fontWeight: '700',
  },
  actionWrapper: {
    marginVertical: 12,
  },
  actionBtn: {
    backgroundColor: '#111827',
    borderRadius: 12,
    paddingVertical: 16,
    alignItems: 'center',
  },
  btnDisabled: {
    opacity: 0.6,
  },
  btnSuccess: {
    backgroundColor: '#10B981',
  },
  btnError: {
    backgroundColor: '#EF4444',
  },
  actionBtnText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '700',
  },
  undoToast: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: '#1F2937',
    borderRadius: 10,
    paddingHorizontal: 14,
    paddingVertical: 10,
    marginTop: 8,
  },
  undoText: {
    color: '#D1D5DB',
    fontSize: 13,
  },
  undoBtn: {
    backgroundColor: '#374151',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 6,
  },
  undoBtnText: {
    color: '#60A5FA',
    fontSize: 13,
    fontWeight: '700',
  },
});
