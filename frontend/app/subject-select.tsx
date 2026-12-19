import { useRouter } from 'expo-router';
import { useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { api } from '../src/api/client';
import { Button, Loading, ScreenHeader } from '../src/components/ui';
import { colors, font, radius, spacing } from '../src/theme';
import { SubjectDetails } from '../src/types';

const LIVE_SUBJECTS = ['Mathematics', 'Biology', 'Chemistry', 'Physics'];

function Choice({
  label,
  selected,
  onPress,
  disabled,
}: {
  label: string;
  selected: boolean;
  onPress: () => void;
  disabled?: boolean;
}) {
  if (disabled) {
    return (
      <View style={[styles.choice, styles.choiceDisabled]}>
        <Text style={[styles.choiceText, styles.choiceTextDisabled]}>{label}</Text>
        <Text style={styles.soonBadge}>Coming soon</Text>
      </View>
    );
  }
  return (
    <Pressable onPress={onPress} style={[styles.choice, selected && styles.choiceSelected]}>
      <Text style={[styles.choiceText, selected && styles.choiceTextSelected]}>{label}</Text>
    </Pressable>
  );
}

export default function SubjectSelect() {
  const router = useRouter();
  const [subjects, setSubjects] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [subject, setSubject] = useState<string | null>(null);
  const [details, setDetails] = useState<SubjectDetails | null>(null);
  const [year, setYear] = useState<string | null>(null);
  const [board, setBoard] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    api
      .subjectsAvailable()
      .then((r) => setSubjects(r.subjects))
      .catch((e: any) => setError(String(e.message || e)))
      .finally(() => setLoading(false));
  }, []);

  async function pickSubject(s: string) {
    setSubject(s);
    setYear(null);
    setBoard(null);
    setDetails(null);
    setError(null);
    try {
      setDetails(await api.subjectDetails(s));
    } catch (e: any) {
      setError(String(e.message || e));
    }
  }

  const years = details ? Object.keys(details.year_groups) : [];
  const boards = details && year ? Object.keys(details.year_groups[year] ?? {}) : [];
  const ready = !!subject && !!year && !!board;

  async function cont() {
    if (!ready) return;
    setSubmitting(true);
    setError(null);
    try {
      const subj = await api.createSubject({ name: subject!, year_group: year!, exam_board: board! });
      router.push({
        pathname: '/dashboard',
        params: { subjectId: subj.id, subjectName: subject!, yearGroup: year!, board: board! },
      });
    } catch (e: any) {
      setError(String(e.message || e));
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <Loading label="Loading subjects…" />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <ScreenHeader title="Choose your course" subtitle="Subject, level and exam board" onBack={() => router.back()} />
        {error ? <Text style={styles.error}>{error}</Text> : null}

        <Text style={styles.label}>Subject</Text>
        <View style={styles.wrap}>
          {subjects.map((s) => (
            <Choice
              key={s}
              label={s}
              selected={subject === s}
              disabled={!LIVE_SUBJECTS.includes(s)}
              onPress={() => pickSubject(s)}
            />
          ))}
        </View>

        {subject && !details ? <ActivityIndicator color={colors.primary} style={{ marginTop: spacing.md }} /> : null}

        {years.length ? (
          <>
            <Text style={styles.label}>Level</Text>
            <View style={styles.wrap}>
              {years.map((y) => (
                <Choice
                  key={y}
                  label={y}
                  selected={year === y}
                  onPress={() => {
                    setYear(y);
                    setBoard(null);
                  }}
                />
              ))}
            </View>
          </>
        ) : null}

        {boards.length ? (
          <>
            <Text style={styles.label}>Exam board</Text>
            <View style={styles.wrap}>
              {boards.map((b) => (
                <Choice key={b} label={b} selected={board === b} onPress={() => setBoard(b)} />
              ))}
            </View>
          </>
        ) : null}
      </ScrollView>

      <View style={styles.footer}>
        <View style={styles.footerInner}>
          <Button label={submitting ? 'Loading…' : 'Continue'} onPress={cont} disabled={!ready || submitting} />
        </View>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  content: { padding: spacing.xl, paddingBottom: spacing.xxl, width: '100%', maxWidth: 600, alignSelf: 'center' },
  label: { fontSize: font.small, fontWeight: '600', color: colors.textMuted, marginTop: spacing.lg, marginBottom: spacing.sm },
  wrap: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm },
  choice: {
    paddingVertical: 11,
    paddingHorizontal: spacing.lg,
    borderRadius: radius.md,
    borderWidth: 1.5,
    borderColor: colors.border,
    backgroundColor: colors.surface,
  },
  choiceSelected: { borderColor: colors.primaryLight, backgroundColor: colors.primarySoft },
  choiceDisabled: { borderColor: colors.divider, backgroundColor: colors.bg, opacity: 0.6, flexDirection: 'row', alignItems: 'center', gap: spacing.sm },
  choiceText: { fontSize: font.small, color: colors.text, fontWeight: '600' },
  choiceTextSelected: { color: colors.primary },
  choiceTextDisabled: { color: colors.textMuted },
  soonBadge: { fontSize: 10.5, color: colors.textMuted, fontStyle: 'italic' },
  error: { color: colors.danger, fontSize: font.small, marginTop: spacing.md },
  footer: { padding: spacing.xl, borderTopWidth: 1, borderTopColor: colors.border, backgroundColor: colors.surface },
  footerInner: { width: '100%', maxWidth: 600, alignSelf: 'center' },
});
