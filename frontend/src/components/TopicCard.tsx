import React from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

import { colors, font, spacing } from '../theme';
import { Topic } from '../types';
import { ProgressBar } from './ProgressBar';

function iconFor(name: string): keyof typeof Ionicons.glyphMap {
  const n = name.toLowerCase();
  if (/(geometry|shape|measure|vector|trig|pythag|circle|angle)/.test(n)) return 'shapes-outline';
  if (/(statistic|data|sampling)/.test(n)) return 'stats-chart-outline';
  if (/(probab|distribution)/.test(n)) return 'dice-outline';
  if (/(algebra|function|equation|sequence|expression|differen|integ|calculus|logarithm)/.test(n))
    return 'analytics-outline';
  if (/(force|mechanic|kinematic|motion|energy|wave|electric|magnet|nuclear|particle|space|field|radiation)/.test(n))
    return 'flash-outline';
  if (/(cell|biolog|organ|gene|inheritance|ecolog|infection|homeo|bioenerg|molecule|exchange)/.test(n))
    return 'leaf-outline';
  if (/(atom|bond|chemi|reaction|acid|redox|mole|energetic|kinetic|element|substance|equilibr)/.test(n))
    return 'flask-outline';
  if (/(shakes|poet|novel|prose|drama|text|literature|love|study|context)/.test(n)) return 'book-outline';
  return 'calculator-outline';
}

export function TopicCard({ topic, onPress }: { topic: Topic; onPress: () => void }) {
  const seeded = topic.questions_generated;
  const pct = topic.mastery_percentage ?? 0;
  const mastered = topic.subtopics_mastered ?? 0;
  const totalTypes = topic.subtopics_total ?? 0;

  return (
    <Pressable
      onPress={seeded ? onPress : undefined}
      style={({ pressed }) => [styles.row, { opacity: !seeded ? 0.55 : pressed ? 0.6 : 1 }]}
    >
      <View style={[styles.ic, !seeded && styles.icDim]}>
        <Ionicons name={iconFor(topic.name)} size={22} color={seeded ? colors.primaryDark : colors.textMuted} />
      </View>
      <View style={styles.body}>
        <View style={styles.top}>
          <Text style={styles.title} numberOfLines={2}>
            {topic.name}
          </Text>
          <Text style={styles.pct}>{seeded ? `${pct}%` : ''}</Text>
        </View>
        {seeded ? (
          <>
            <ProgressBar value={pct / 100} trackColor={colors.red} fillColor={colors.green} height={13} />
            <Text style={styles.stats}>
              {mastered}/{totalTypes} mastered
            </Text>
          </>
        ) : (
          <Text style={styles.soon}>Coming soon</Text>
        )}
      </View>
      {seeded ? <Ionicons name="chevron-forward" size={20} color={colors.textMuted} style={styles.chev} /> : null}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'center', gap: spacing.md, paddingVertical: 18 },
  ic: {
    width: 46,
    height: 46,
    borderRadius: 14,
    backgroundColor: colors.greenSoft,
    alignItems: 'center',
    justifyContent: 'center',
  },
  icDim: { backgroundColor: colors.surfaceAlt },
  body: { flex: 1, minWidth: 0 },
  top: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 9 },
  // Semi-bold on the title only; the percentage and stats stay regular weight.
  title: { fontSize: 20, fontWeight: '600', color: colors.text, flex: 1, paddingRight: spacing.sm },
  pct: { fontSize: font.body, fontWeight: '400', color: colors.text },
  stats: { fontSize: font.small, fontWeight: '400', color: colors.textMuted, marginTop: 9 },
  soon: { fontSize: font.small, color: colors.textMuted, marginTop: 2 },
  chev: { alignSelf: 'center', marginLeft: 4 },
});
