import React from 'react';
import { StyleSheet, View } from 'react-native';

import { colors } from '../theme';

export function ProgressBar({
  value,
  height = 12,
  trackColor,
  fillColor,
}: {
  value: number;
  height?: number;
  trackColor?: string;
  fillColor?: string;
}) {
  const pct = Math.max(0, Math.min(1, value || 0)) * 100;
  return (
    <View style={[styles.track, { height, backgroundColor: trackColor ?? colors.track }]}>
      <View style={[styles.fill, { width: `${pct}%`, height, backgroundColor: fillColor ?? colors.primary }]} />
    </View>
  );
}

const styles = StyleSheet.create({
  // Square ends: a flat rectangular bar, not a pill.
  track: { borderRadius: 0, overflow: 'hidden', width: '100%' },
  fill: { borderRadius: 0 },
});
