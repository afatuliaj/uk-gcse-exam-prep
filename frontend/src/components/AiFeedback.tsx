import { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { AnswerResult } from '../types';
import { colors, font, radius, spacing } from '../theme';
import { Button } from './ui';

export function AiFeedback({ result }: { result: AnswerResult }) {
  const [showPlan, setShowPlan] = useState(false);
  return (
    <View style={styles.box}>
      <Text style={styles.title}>Practice mark · {result.score}/{result.max_marks}</Text>
      <Text style={styles.note}>An estimated practice mark, not an official examiner grade.</Text>
      <Text style={styles.body}>{result.feedback}</Text>
      {!!result.strengths?.length && <>
        <Text style={styles.title}>What earned marks</Text>
        {result.strengths.map((text, index) => <Text key={index} style={styles.body}>{text}</Text>)}
      </>}
      {!!result.improvements?.length && <>
        <Text style={styles.title}>How to improve</Text>
        {result.improvements.map((text, index) => <Text key={index} style={styles.body}>{index + 1}. {text}</Text>)}
      </>}
      {!!result.model_answer && <>
        <Button variant="ghost" label={showPlan ? 'Hide answer plan' : 'Show answer plan'} onPress={() => setShowPlan(value => !value)} />
        {showPlan && <Text style={styles.body}>{result.model_answer}</Text>}
      </>}
    </View>
  );
}

const styles = StyleSheet.create({
  box: { padding: spacing.lg, borderRadius: radius.md, borderWidth: 1, borderColor: colors.primaryLight, backgroundColor: colors.surface, gap: spacing.md },
  title: { fontSize: font.body, fontWeight: '600', color: colors.text },
  note: { fontSize: font.small, lineHeight: 21, color: colors.textMuted },
  body: { fontSize: font.body, lineHeight: 24, color: colors.text },
});
