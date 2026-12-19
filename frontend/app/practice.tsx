import { Ionicons } from '@expo/vector-icons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { api } from '../src/api/client';
import { ProgressBar } from '../src/components/ProgressBar';
import { QuestionCard } from '../src/components/QuestionCard';
import { AiFeedback } from '../src/components/AiFeedback';
import { MarkingHandoff } from '../src/components/MarkingHandoff';
import { Button, Loading, ScreenHeader } from '../src/components/ui';
import { normalizeText } from '../src/format';
import { colors, font, radius, spacing } from '../src/theme';
import { AnswerResult, Question } from '../src/types';

export default function Practice() {
  const router = useRouter();
  const params = useLocalSearchParams<{
    topicId: string;
    topicName: string;
    subjectId: string;
    subjectName: string;
    yearGroup: string;
    board: string;
  }>();
  const topicId = String(params.topicId);

  const [questions, setQuestions] = useState<Question[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [idx, setIdx] = useState(0);
  const [answer, setAnswer] = useState('');
  const [partAnswers, setPartAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<AnswerResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [correctCount, setCorrectCount] = useState(0);
  const [marksEarned, setMarksEarned] = useState(0);
  const [pendingId, setPendingId] = useState<string | null>(null);
  const [hasQueuedAnswers, setHasQueuedAnswers] = useState(false);

  useEffect(() => {
    if (!pendingId) return;
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        const marked = await api.markingRequest(pendingId!);
        if (!active) return;
        if (!('pending_marking' in marked)) {
          setResult(marked);
          setPendingId(null);
          setError(null);
          if (marked.is_correct) setCorrectCount(count => count + 1);
          setMarksEarned(marks => marks + marked.score);
          return;
        }
      } catch (error: any) {
        if (active) setError(String(error.message || error));
      }
      if (active) timer = setTimeout(poll, 3000);
    }
    poll();
    return () => { active = false; clearTimeout(timer); };
  }, [pendingId]);

  useEffect(() => {
    api
      .questions(topicId, 10)
      .then((r) => setQuestions(r.questions))
      .catch((e: any) => setError(String(e.message || e)))
      .finally(() => setLoading(false));
  }, [topicId, params.subjectName]);

  const q = questions[idx];
  const totalMarks = useMemo(() => questions.reduce((s, x) => s + (x.marks || 0), 0), [questions]);
  const isLast = idx === questions.length - 1;
  const graded = !!result;

  async function submit() {
    if (!q || busy) return;
    const multi = (q.parts?.length ?? 0) > 0;
    // A multi-part question is ready once any part has been attempted.
    const ready = multi ? Object.values(partAnswers).some((v) => v.trim()) : !!answer.trim();
    if (!ready) return;
    setBusy(true);
    setError(null);
    try {
      const r = await api.submitAnswer(
        multi
          ? { question_id: q.id, topic_id: topicId, user_answer: '', part_answers: partAnswers }
          : { question_id: q.id, topic_id: topicId, user_answer: answer }
      );
      if ('pending_marking' in r) {
        setPendingId(r.request_id);
        setHasQueuedAnswers(true);
      } else {
        setResult(r);
        if (r.is_correct) setCorrectCount((c) => c + 1);
        setMarksEarned((m) => m + r.score);
      }
    } catch (e: any) {
      setError(String(e.message || e));
    } finally {
      setBusy(false);
    }
  }

  async function next() {
    if (isLast) {
      if (hasQueuedAnswers) {
        router.replace('/marking');
        return;
      }
      try {
        await api.completeSession({
          topic_id: topicId,
          total_questions: questions.length,
          correct_answers: correctCount,
          total_marks: totalMarks,
          marks_earned: marksEarned,
        });
      } catch {
        // non-fatal: results still show from local tallies
      }
      router.replace({
        pathname: '/results',
        params: {
          correct: String(correctCount),
          total: String(questions.length),
          marksEarned: String(marksEarned),
          totalMarks: String(totalMarks),
          topicId,
          topicName: String(params.topicName ?? ''),
          subjectId: String(params.subjectId ?? ''),
          subjectName: String(params.subjectName ?? ''),
          yearGroup: String(params.yearGroup ?? ''),
          board: String(params.board ?? ''),
        },
      });
      return;
    }
    setIdx((i) => i + 1);
    setAnswer('');
    setPartAnswers({});
    setResult(null);
    setPendingId(null);
    setError(null);
  }

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <Loading label="Loading questions…" />
      </SafeAreaView>
    );
  }

  if (error && !questions.length) {
    return (
      <SafeAreaView style={styles.safe}>
        <View style={styles.content}>
          <ScreenHeader title="Practice" onBack={() => router.back()} />
          <Text style={styles.error}>{error}</Text>
        </View>
      </SafeAreaView>
    );
  }

  if (!q) {
    return (
      <SafeAreaView style={styles.safe}>
        <View style={styles.content}>
          <ScreenHeader title={String(params.topicName ?? 'Practice')} onBack={() => router.back()} />
          <Text style={styles.muted}>No questions available for this topic yet.</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe} edges={['top', 'bottom']}>
      <View style={styles.top}>
        <ScreenHeader
          title={String(params.topicName ?? 'Practice')}
          subtitle={`Question ${idx + 1} of ${questions.length}`}
          onBack={() => router.back()}
        />
        <ProgressBar value={(idx + (result ? 1 : 0)) / questions.length} />
      </View>

      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <QuestionCard
          question={q}
          value={answer}
          onChange={setAnswer}
          partAnswers={partAnswers}
          onPartChange={(label, v) => setPartAnswers((a) => ({ ...a, [label]: v }))}
          partResults={result?.parts}
          locked={!!result || !!pendingId || busy}
          correctAnswer={graded ? result?.correct_answer : undefined}
          board={String(params.board ?? '')}
        />

        {result?.marking_method === 'chat' ? <AiFeedback key={q.id} result={result} /> : graded
          ? (() => {
              const maxM = result?.max_marks ?? q.marks;
              const sc = result?.score ?? 0;
              const state = sc >= maxM ? 'full' : sc > 0 ? 'partial' : 'zero';
              const cfg = {
                full: { style: styles.feedbackOk, icon: 'checkmark-circle', color: colors.success, label: 'Correct' },
                partial: { style: styles.feedbackPartial, icon: 'alert-circle', color: colors.warning, label: 'Partial' },
                zero: { style: styles.feedbackBad, icon: 'close-circle', color: colors.danger, label: 'Not quite' },
              }[state];
              return (
                <View style={[styles.feedback, cfg.style]}>
                  <View style={styles.feedbackHead}>
                    <Ionicons name={cfg.icon as any} size={20} color={cfg.color} />
                    <Text style={styles.feedbackTitle}>
                      {cfg.label} · {sc}/{maxM} marks
                    </Text>
                  </View>
                  {result?.feedback ? <Text style={styles.feedbackText}>{result.feedback}</Text> : null}
                  {state !== 'full' && result?.correct_answer ? (
                    <Text style={styles.feedbackAnswer}>Answer: {normalizeText(result.correct_answer)}</Text>
                  ) : null}
                </View>
              );
            })()
          : null}

        {pendingId ? <MarkingHandoff /> : !result && q.self_mark ? <Text style={styles.muted}>Save your extended written answer to the review inbox for manual marking. No external AI API calls are used.</Text> : null}

        {error ? <Text style={styles.error}>{error}</Text> : null}

        <View style={styles.actions}>
          {pendingId ? <Button label={isLast ? 'View saved answers' : 'Next question'} onPress={next} /> : !result ? (
            <Button label={busy ? 'Saving...' : q.self_mark ? 'Save for review' : 'Submit answer'} onPress={submit} disabled={busy || ((q.parts?.length ?? 0) > 0 ? !Object.values(partAnswers).some((v) => v.trim()) : !answer.trim())} />
          ) : graded ? (
            <Button label={isLast ? 'Finish' : 'Next question'} onPress={next} variant="success" />
          ) : null}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  top: { paddingHorizontal: spacing.lg, paddingTop: spacing.sm, width: '100%', maxWidth: 600, alignSelf: 'center' },
  content: {
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.md,
    gap: spacing.lg,
    width: '100%',
    maxWidth: 600,
    alignSelf: 'center',
  },
  actions: { marginTop: spacing.xs },
  error: { color: colors.danger, fontSize: font.small, marginTop: spacing.md },
  muted: { color: colors.textMuted, fontSize: font.body, marginTop: spacing.md },
  feedback: { borderRadius: radius.md, padding: spacing.lg, borderWidth: 1 },
  feedbackOk: { backgroundColor: colors.successSoft, borderColor: colors.success },
  feedbackPartial: { backgroundColor: '#fef3c7', borderColor: colors.warning },
  feedbackBad: { backgroundColor: colors.dangerSoft, borderColor: colors.danger },
  feedbackHead: { flexDirection: 'row', alignItems: 'center', gap: spacing.sm },
  feedbackTitle: { fontSize: font.body, fontWeight: '600', color: colors.text },
  feedbackText: { fontSize: font.small, color: colors.text, marginTop: spacing.sm, lineHeight: 20 },
  feedbackAnswer: { fontSize: font.small, color: colors.text, marginTop: spacing.sm, fontWeight: '600' },
  selfBox: { borderRadius: radius.md, padding: spacing.lg, borderWidth: 1, borderColor: colors.border, backgroundColor: colors.surface, gap: spacing.sm },
  selfTitle: { fontSize: font.body, fontWeight: '600', color: colors.text },
  selfModel: { fontSize: font.small, color: colors.textMuted, lineHeight: 20 },
  selfPrompt: { fontSize: font.small, color: colors.text, marginTop: spacing.sm },
  selfScores: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm, marginTop: spacing.sm },
  scoreBtn: {
    width: 42,
    height: 42,
    borderRadius: radius.md,
    borderWidth: 1.5,
    borderColor: colors.primaryLight,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: colors.primarySoft,
  },
  scoreBtnText: { fontSize: font.body, fontWeight: '600', color: colors.primary },
});
