import { Ionicons } from '@expo/vector-icons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { api } from '../src/api/client';
import { ProgressBar } from '../src/components/ProgressBar';
import { QuestionCard } from '../src/components/QuestionCard';
import { AiFeedback } from '../src/components/AiFeedback';
import { MarkingHandoff } from '../src/components/MarkingHandoff';
import { Button, Loading } from '../src/components/ui';
import { colors, font, radius, spacing } from '../src/theme';
import { AnswerResponse, Question, Topic } from '../src/types';

// A mixed practice set, not a replica of an official paper or its option structure.
const TARGET_MARKS = 60;
const MINUTES = 60;

function shuffle<T>(xs: T[]): T[] {
  const a = [...xs];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

export default function Mock() {
  const router = useRouter();
  const { subjectId, subjectName, board } = useLocalSearchParams<{
    subjectId: string;
    subjectName: string;
    yearGroup: string;
    board: string;
  }>();

  const [paper, setPaper] = useState<{ q: Question; topicId: string }[]>([]);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  // Multi-part answers are keyed "<questionId>::<partLabel>" so one flat map covers the paper.
  const [partAnswers, setPartAnswers] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<{ score: number; total: number } | null>(null);
  const [secondsLeft, setSecondsLeft] = useState(MINUTES * 60);
  const startedRef = useRef(false);
  const [markedCount, setMarkedCount] = useState(0);
  const [waiting, setWaiting] = useState(false);
  const submittedRef = useRef<Record<string, AnswerResponse>>({});
  const savingRef = useRef(false);

  useEffect(() => {
    if (!subjectId || startedRef.current) return;
    startedRef.current = true;
    (async () => {
      try {
        if (typeof window !== 'undefined') {
          try {
            const saved = JSON.parse(window.localStorage.getItem(`school-mixed-${subjectId}`) || 'null');
            if (saved?.version === 1 && Array.isArray(saved.paper) && saved.paper.length) {
              setPaper(saved.paper);
              setAnswers(saved.answers || {});
              setPartAnswers(saved.partAnswers || {});
              submittedRef.current = saved.submitted || {};
              setSecondsLeft(saved.secondsLeft ?? MINUTES * 60);
              setWaiting(!!saved.waiting);
              return;
            }
          } catch { /* A broken browser cache must not prevent a new practice set. */ }
        }
        const { topics } = await api.topics(String(subjectId));
        const playable = (topics as Topic[]).filter((t) => t.questions_generated);
        // Pull a pool from every topic, then interleave so the paper roams the syllabus.
        const perTopic = shuffle(await Promise.all(
          playable.map(async (t) => {
            const r = await api.questions(t.id, 40);
            return shuffle(r.questions).map((q) => ({ q, topicId: t.id }));
          })
        ));
        const built: { q: Question; topicId: string }[] = [];
        let marks = 0;
        let round = 0;
        while (marks < TARGET_MARKS) {
          let added = false;
          for (const list of perTopic) {
            const item = list[round];
            if (!item) continue;
            built.push(item);
            marks += item.q.marks ?? 1;
            added = true;
            if (marks >= TARGET_MARKS) break;
          }
          if (!added) break;
          round += 1;
        }
        if (!built.length) setError('No questions available for a mock yet.');
        setPaper(built);
        const minutesPerMark = 1;
        setSecondsLeft(Math.ceil(marks * minutesPerMark) * 60);
      } catch (e: any) {
        setError(String(e.message || e));
      } finally {
        setLoading(false);
      }
    })();
  }, [subjectId, subjectName]);

  useEffect(() => {
    if (loading || result || submitting || waiting) return;
    const id = setInterval(() => setSecondsLeft((s) => Math.max(0, s - 1)), 1000);
    return () => clearInterval(id);
  }, [loading, result, submitting, waiting]);

  const totalMarks = paper.reduce((s, p) => s + (p.q.marks ?? 0), 0);

  useEffect(() => {
    if (typeof window === 'undefined' || loading || !paper.length) return;
    try {
      if (result) window.localStorage.removeItem(`school-mixed-${subjectId}`);
      else window.localStorage.setItem(`school-mixed-${subjectId}`, JSON.stringify({
        version: 1, paper, answers, partAnswers, submitted: submittedRef.current, waiting, secondsLeft,
      }));
    } catch { /* Server-saved written answers remain available if browser storage is full. */ }
  }, [loading, paper, answers, partAnswers, waiting, secondsLeft, result, subjectId, markedCount]);

  async function saveResult() {
    const score = Object.values(submittedRef.current).reduce((sum, r) => sum + ('pending_marking' in r ? 0 : r.score), 0);
    await api.completeMock({ subject_id: String(subjectId), score, total_marks: totalMarks });
    setResult({ score, total: totalMarks });
  }

  async function finish() {
    if (savingRef.current) return;
    savingRef.current = true;
    setSubmitting(true);
    setError(null);
    try {
    for (const { q, topicId } of paper) {
      if (submittedRef.current[q.id]) continue;
      const multi = (q.parts?.length ?? 0) > 0;
      const pa = Object.fromEntries(
        Object.entries(partAnswers)
          .filter(([k]) => k.startsWith(`${q.id}::`))
          .map(([k, v]) => [k.slice(q.id.length + 2), v])
      );
      const plain = answers[q.id];
      if (multi ? !Object.values(pa).some((v) => v.trim()) : !plain?.trim()) continue;
        const r = await api.submitAnswer(
          multi
            ? { question_id: q.id, topic_id: topicId, user_answer: '', part_answers: pa }
            : { question_id: q.id, topic_id: topicId, user_answer: plain }
        );
        submittedRef.current[q.id] = r;
        setMarkedCount(Object.keys(submittedRef.current).length);
    }
    if (Object.values(submittedRef.current).some(r => 'pending_marking' in r)) setWaiting(true);
    else await saveResult();
    } catch (e: any) {
      setError(`Could not complete scoring: ${e.message || e}. Your answers are retained; please retry.`);
    } finally {
      savingRef.current = false;
      setSubmitting(false);
    }
  }

  useEffect(() => {
    if (!waiting) return;
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        for (const [id, response] of Object.entries(submittedRef.current)) {
          if ('pending_marking' in response) {
            const marked = await api.markingRequest(response.request_id);
            if (!active) return;
            submittedRef.current[id] = marked;
          }
        }
        if (!active) return;
        setError(null);
        setMarkedCount(Object.values(submittedRef.current).filter(r => !('pending_marking' in r)).length);
        if (!Object.values(submittedRef.current).some(r => 'pending_marking' in r)) {
          await saveResult();
          if (active) setWaiting(false);
          return;
        }
      } catch (error: any) {
        if (active) setError(String(error.message || error));
      }
      if (active) timer = setTimeout(poll, 3000);
    }
    poll();
    return () => { active = false; clearTimeout(timer); };
    // The paper and total marks are fixed before waiting begins. Responses live in a ref.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [waiting]);

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <Loading label="Building your paper…" />
      </SafeAreaView>
    );
  }

  if (error && !paper.length) {
    return (
      <SafeAreaView style={styles.safe}>
        <View style={styles.center}>
          <Text style={styles.error}>{error}</Text>
          <Button label="Back" variant="ghost" onPress={() => router.back()} />
        </View>
      </SafeAreaView>
    );
  }

  if (result) {
    const pct = result.total ? Math.round((result.score / result.total) * 100) : 0;
    return (
      <SafeAreaView style={styles.safe}>
        <ScrollView contentContainerStyle={styles.resultWrap}>
          <View style={styles.badge}>
            <Ionicons name="document-text-outline" size={28} color={colors.white} />
          </View>
          <Text style={styles.bigPct}>{pct}%</Text>
          <Text style={styles.resultSub}>
            {result.score} out of {result.total} marks
          </Text>
          <View style={styles.resultCard}>
            <ProgressBar value={result.total ? result.score / result.total : 0} height={13} trackColor={colors.red} fillColor={colors.green} />
          </View>
          <View style={{ gap: spacing.md, width: '100%' }}>
            {paper.some(({ q }) => submittedRef.current[q.id]?.marking_method === 'chat') && <Text style={styles.resultSub}>Extended written marks are practice estimates from the review inbox, not official examiner grades.</Text>}
            {paper.map(({ q }, index) => {
              const response = submittedRef.current[q.id];
              const marked = response && !('pending_marking' in response) ? response : undefined;
              return <View key={q.id} style={{ gap: spacing.md }}>
                <Text style={styles.qNum}>Question {index + 1}</Text>
                <QuestionCard question={q} value={answers[q.id] ?? ''} onChange={() => {}} locked board={String(board)}
                  partAnswers={Object.fromEntries(Object.entries(partAnswers).filter(([key]) => key.startsWith(`${q.id}::`)).map(([key, value]) => [key.slice(q.id.length + 2), value]))}
                  partResults={marked?.parts} />
                {marked?.marking_method === 'chat' ? <AiFeedback result={marked} /> : <Text style={styles.resultSub}>{marked ? `${marked.score}/${q.marks} marks. ${marked.feedback}` : `Not answered: 0/${q.marks} marks.`}</Text>}
              </View>;
            })}
            <Button label="Back to topics" onPress={() => router.back()} />
          </View>
        </ScrollView>
      </SafeAreaView>
    );
  }

  const mm = String(Math.floor(secondsLeft / 60)).padStart(2, '0');
  const ss = String(secondsLeft % 60).padStart(2, '0');
  const answered = paper.filter(({ q }) =>
    (q.parts?.length ?? 0) > 0
      ? Object.entries(partAnswers).some(([k, v]) => k.startsWith(`${q.id}::`) && v.trim())
      : (answers[q.id] ?? '').trim()
  ).length;

  // The whole paper scrolls as one document, with a rule between questions in place
  // of a page break, so it reads like a printed exam rather than a quiz.
  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <View style={styles.topWrap}>
        <View style={styles.top}>
          <Pressable onPress={() => router.back()} hitSlop={8}>
            <Ionicons name="close" size={22} color={colors.textMuted} />
          </Pressable>
          <Text style={styles.counter}>
            {answered} of {paper.length} answered · {totalMarks} marks
          </Text>
          <Text style={[styles.timer, secondsLeft < 300 && { color: colors.red }]}>
            {mm}:{ss}
          </Text>
        </View>
      </View>

      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <Text style={styles.resultSub}>Timed mixed practice. This set can include optional topics and does not reproduce an official paper.</Text>
        {waiting ? <><MarkingHandoff /><Text style={styles.resultSub}>{markedCount} of {answered} answers marked. This page updates when marking is complete.</Text><Button label="View saved answers" variant="ghost" onPress={() => router.push('/marking')} /></> : paper.some(({ q }) => q.self_mark) && <Text style={styles.resultSub}>Finish to submit automatic answers and queue extended written answers in the review inbox.</Text>}
        {submitting && <Text style={styles.resultSub}>Saving answers...</Text>}
        {error ? <Text style={styles.error}>{error}</Text> : null}
        {paper.map(({ q }, i) => (
          <View key={q.id}>
            <Text style={styles.qNum}>Question {i + 1}</Text>
            <QuestionCard
              question={q}
              value={answers[q.id] ?? ''}
              onChange={(v) => setAnswers((a) => ({ ...a, [q.id]: v }))}
              partAnswers={Object.fromEntries(
                Object.entries(partAnswers)
                  .filter(([k]) => k.startsWith(`${q.id}::`))
                  .map(([k, v]) => [k.slice(q.id.length + 2), v])
              )}
              onPartChange={(label, v) =>
                setPartAnswers((a) => ({ ...a, [`${q.id}::${label}`]: v }))
              }
              locked={submitting || waiting || secondsLeft === 0 || Object.keys(submittedRef.current).length > 0}
              board={String(board ?? '')}
            />
            {i < paper.length - 1 ? <View style={styles.pageBreak} /> : null}
          </View>
        ))}

        <View style={styles.endWrap}>
          <View style={styles.pageBreak} />
          <Text style={styles.endNote}>End of paper</Text>
          <Button label={submitting ? 'Saving...' : waiting ? 'Awaiting review' : 'Finish paper'} onPress={finish} disabled={submitting || waiting} />
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  topWrap: { borderBottomWidth: 1, borderBottomColor: colors.border, backgroundColor: colors.surface },
  top: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.md,
    width: '100%',
    maxWidth: 600,
    alignSelf: 'center',
  },
  topInner: { width: '100%', maxWidth: 600, alignSelf: 'center', paddingHorizontal: spacing.lg, paddingBottom: spacing.md },
  counter: { fontSize: font.small, color: colors.textMuted },
  timer: { fontSize: font.body, fontWeight: '600', color: colors.text, fontVariant: ['tabular-nums'] },
  content: {
    padding: spacing.lg,
    paddingBottom: spacing.xxl,
    width: '100%',
    maxWidth: 600,
    alignSelf: 'center',
    gap: spacing.lg,
  },
  qNum: { fontSize: font.small, color: colors.textMuted, marginBottom: spacing.sm },
  // Stands in for a page break: a solid rule with generous space either side.
  pageBreak: {
    height: 1,
    backgroundColor: colors.text,
    opacity: 0.18,
    marginTop: spacing.xxl,
    marginBottom: spacing.xxl,
  },
  endWrap: { gap: spacing.lg },
  endNote: { fontSize: font.small, color: colors.textMuted, textAlign: 'center' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: spacing.lg, padding: spacing.xl },
  error: { color: colors.danger, fontSize: font.body, textAlign: 'center' },
  resultWrap: {
    flexGrow: 1,
    justifyContent: 'center',
    alignItems: 'center',
    gap: spacing.md,
    padding: spacing.xl,
    width: '100%',
    maxWidth: 600,
    alignSelf: 'center',
  },
  badge: {
    width: 64,
    height: 64,
    borderRadius: radius.xl,
    backgroundColor: colors.text,
    alignItems: 'center',
    justifyContent: 'center',
  },
  bigPct: { fontSize: 44, fontWeight: '600', color: colors.text },
  resultSub: { fontSize: font.body, color: colors.textMuted },
  resultCard: { width: '100%', marginVertical: spacing.lg },
});
