import { useState } from 'react';
import { StyleSheet, Text, TextInput, View } from 'react-native';
import { AnswerResult } from '../types';
import { colors, font, radius, spacing } from '../theme';
import { Button } from './ui';

/** Supports full A-level tariffs without rendering a row of thirty score buttons. */
export function SelfAssessment({ result, busy, onScore }: {
  result: AnswerResult;
  busy: boolean;
  onScore: (score: number) => void;
}) {
  const [value, setValue] = useState('');
  const max = result.max_marks ?? 0;
  const valid = /^\d+$/.test(value) && Number(value) <= max;
  return (
    <View style={styles.box}>
      <Text style={styles.title}>Review and mark your answer</Text>
      <Text style={styles.note}>Compare your reasoning with the answer plan and rubric. This is a self-assessed practice score.</Text>
      {result.model_answer ? <Text style={styles.body}>{result.model_answer}</Text> : null}
      {result.marking_points?.map((point, index) => (
        <Text key={index} style={styles.body}>
          {point.text}{point.marks > 0 ? ` (${point.marks} marks)` : ''}
        </Text>
      ))}
      <Text style={styles.title}>Your score out of {max}</Text>
      <TextInput
        accessibilityLabel={`Self-assessed score out of ${max}`}
        value={value}
        onChangeText={setValue}
        keyboardType="number-pad"
        editable={!busy}
        placeholder={`0 to ${max}`}
        placeholderTextColor={colors.textMuted}
        style={styles.input}
      />
      {value && !valid ? <Text style={styles.error}>Enter a whole number from 0 to {max}.</Text> : null}
      <Button label={busy ? 'Saving score...' : 'Save score'} disabled={!valid || busy} onPress={() => onScore(Number(value))} />
    </View>
  );
}

const styles = StyleSheet.create({
  box: { padding: spacing.lg, borderRadius: radius.md, borderWidth: 1, borderColor: colors.border, backgroundColor: colors.surface, gap: spacing.md },
  title: { fontSize: font.body, fontWeight: '600', color: colors.text },
  note: { fontSize: font.small, lineHeight: 21, color: colors.textMuted },
  body: { fontSize: font.body, lineHeight: 24, color: colors.text },
  input: { minHeight: 48, padding: spacing.md, borderWidth: 1, borderColor: colors.border, borderRadius: radius.md, color: colors.text, fontSize: font.body },
  error: { color: colors.danger, fontSize: font.small },
});
