import { Ionicons } from '@expo/vector-icons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { ProgressBar } from '../src/components/ProgressBar';
import { Button, Card } from '../src/components/ui';
import { colors, font, radius, spacing } from '../src/theme';

function Row({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.row}>
      <Text style={styles.rowLabel}>{label}</Text>
      <Text style={styles.rowValue}>{value}</Text>
    </View>
  );
}

export default function Results() {
  const router = useRouter();
  const p = useLocalSearchParams<{
    correct: string;
    total: string;
    marksEarned: string;
    totalMarks: string;
    topicId: string;
    topicName: string;
    subjectId: string;
    subjectName: string;
    yearGroup: string;
    board: string;
  }>();

  const correct = Number(p.correct ?? 0);
  const total = Number(p.total ?? 0);
  const marksEarned = Number(p.marksEarned ?? 0);
  const totalMarks = Number(p.totalMarks ?? 0);
  const pct = totalMarks > 0 ? Math.round((marksEarned / totalMarks) * 100) : 0;
  const message =
    pct >= 80 ? 'Excellent work!' : pct >= 60 ? 'Good effort!' : pct >= 40 ? 'Keep practising!' : 'Every attempt helps — try again!';

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.hero}>
          <View style={styles.badge}>
            <Ionicons name="trophy" size={30} color={colors.white} />
          </View>
          <Text style={styles.pct}>{pct}%</Text>
          <Text style={styles.message}>{message}</Text>
          {p.topicName ? <Text style={styles.topic}>{String(p.topicName)}</Text> : null}
        </View>

        <Card style={{ gap: spacing.md }}>
          <Row label="Marks earned" value={`${marksEarned} / ${totalMarks}`} />
          <ProgressBar value={totalMarks > 0 ? marksEarned / totalMarks : 0} />
          <Row label="Correct answers" value={`${correct} / ${total}`} />
        </Card>

        <View style={{ gap: spacing.md }}>
          <Button
            label="Practice again"
            onPress={() =>
              router.replace({
                pathname: '/practice',
                params: {
                  topicId: String(p.topicId),
                  topicName: String(p.topicName ?? ''),
                  subjectId: String(p.subjectId ?? ''),
                  subjectName: String(p.subjectName ?? ''),
                  yearGroup: String(p.yearGroup ?? ''),
                  board: String(p.board ?? ''),
                },
              })
            }
          />
          <Button
            label="Back to topics"
            variant="ghost"
            onPress={() =>
              router.replace({
                pathname: '/dashboard',
                params: {
                  subjectId: String(p.subjectId ?? ''),
                  subjectName: String(p.subjectName ?? ''),
                  yearGroup: String(p.yearGroup ?? ''),
                  board: String(p.board ?? ''),
                },
              })
            }
          />
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  content: { padding: spacing.xl, gap: spacing.xl, flexGrow: 1, justifyContent: 'center', width: '100%', maxWidth: 600, alignSelf: 'center' },
  hero: { alignItems: 'center', gap: spacing.xs },
  badge: {
    width: 64,
    height: 64,
    borderRadius: radius.xl,
    backgroundColor: colors.primary,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: spacing.sm,
  },
  pct: { fontSize: 44, fontWeight: '600', color: colors.text },
  message: { fontSize: font.h3, fontWeight: '600', color: colors.primary },
  topic: { fontSize: font.small, color: colors.textMuted },
  row: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  rowLabel: { fontSize: font.body, color: colors.textMuted },
  rowValue: { fontSize: font.body, fontWeight: '600', color: colors.text },
});
