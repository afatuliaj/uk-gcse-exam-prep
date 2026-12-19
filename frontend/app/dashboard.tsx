import { Ionicons } from '@expo/vector-icons';
import { useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Linking, Modal, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { api } from '../src/api/client';
import { ProgressBar } from '../src/components/ProgressBar';
import { TopicCard } from '../src/components/TopicCard';
import { Button, Loading } from '../src/components/ui';
import { colors, font, radius, spacing } from '../src/theme';
import { MockSummary, Topic } from '../src/types';

const INFO_POINTS = [
  'Each topic is made of question types (subtopics).',
  'Get a type right 3 times to master it. It turns green.',
  'The bar shows how much of the topic you have mastered (green) versus still to go (red).',
  '100% means you have reliably nailed every type.',
  'Mathematics and Science questions are marked automatically against authored rubrics; extended answers can be queued for manual review.',
];

export default function Dashboard() {
  const router = useRouter();
  const { subjectId, subjectName, yearGroup, board } = useLocalSearchParams<{
    subjectId: string;
    subjectName: string;
    yearGroup: string;
    board: string;
  }>();
  const [topics, setTopics] = useState<Topic[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showInfo, setShowInfo] = useState(false);
  const [mocks, setMocks] = useState<MockSummary>({ count: 0, latest_percentage: null });
  const [course, setCourse] = useState<Record<string, any> | null>(null);

  useFocusEffect(useCallback(() => {
    let active = true;
    api.subjectDetails(String(subjectName)).then((details) => {
      if (active) setCourse(details.year_groups[String(yearGroup)]?.[String(board)]?.assessment_structure ?? null);
    }).catch(() => { if (active) setCourse(null); });
    return () => { active = false; };
  }, [subjectName, yearGroup, board]));

  const load = useCallback(async () => {
    if (!subjectId) return;
    try {
      const r = await api.topics(String(subjectId));
      setTopics(r.topics);
      // A failed mock lookup must not blank the dashboard, so it is handled separately.
      try {
        setMocks(await api.mockSummary(String(subjectId)));
      } catch {
        /* leave the default "no mocks yet" state */
      }
    } catch (e: any) {
      setError(String(e.message || e));
    } finally {
      setLoading(false);
    }
  }, [subjectId]);

  useFocusEffect(
    useCallback(() => {
      load();
    }, [load])
  );

  function openTopic(t: Topic) {
    router.push({
      pathname: '/practice',
      params: {
        topicId: t.id,
        topicName: t.name,
        subjectId: String(subjectId),
        subjectName: String(subjectName ?? ''),
        yearGroup: String(yearGroup ?? ''),
        board: String(board ?? ''),
      },
    });
  }

  const mastered = topics.reduce((s, t) => s + (t.subtopics_mastered ?? 0), 0);
  const totalTypes = topics.reduce((s, t) => s + (t.subtopics_total ?? 0), 0);
  const overall = totalTypes > 0 ? mastered / totalTypes : 0;

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <Loading label="Loading topics…" />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.topbar}>
          <Pressable onPress={() => router.back()} style={styles.chev} hitSlop={8}>
            <Ionicons name="chevron-back" size={20} color={colors.primary} />
          </Pressable>
          <Pressable onPress={() => setShowInfo(true)} style={styles.info} hitSlop={8}>
            <Ionicons name="information-circle-outline" size={26} color={colors.textMuted} />
          </Pressable>
        </View>

        <Text style={styles.heading}>{String(subjectName ?? 'Topics')}</Text>
        <Text style={styles.subtitle}>{[yearGroup, board].filter(Boolean).join(' · ')}</Text>
          <Button label="Saved answers and marks" variant="ghost" onPress={() => router.push('/marking')} />
        {course?.option_guidance ? (
          <View style={{ gap: spacing.sm, marginBottom: spacing.md }}>
            <Text style={styles.subtitle}>{course.option_guidance}</Text>
            <Text style={styles.subtitle}>{course.practice_note}</Text>
            <Pressable accessibilityRole="link" onPress={() => Linking.openURL(course.specification_url)}>
              <Text style={{ color: colors.primary }}>Official specification ({course.specification_code})</Text>
            </Pressable>
          </View>
        ) : null}

        <View style={styles.overallWrap}>
          <ProgressBar value={overall} height={7} />
        </View>

        {error ? <Text style={styles.error}>{error}</Text> : null}

        <View style={styles.card}>
          {topics.map((t, i) => (
            <View key={t.id}>
              <TopicCard topic={t} onPress={() => openTopic(t)} />
              {i < topics.length - 1 ? <View style={styles.divider} /> : null}
            </View>
          ))}
        </View>

        <Pressable
          onPress={() =>
            router.push({
              pathname: '/mock',
              params: {
                subjectId: String(subjectId),
                subjectName: String(subjectName ?? ''),
                yearGroup: String(yearGroup ?? ''),
                board: String(board ?? ''),
              },
            })
          }
          style={({ pressed }) => [styles.mockCard, pressed && { opacity: 0.85 }]}
        >
          <View style={styles.mockIcon}>
            <Ionicons name="document-text-outline" size={22} color={colors.primaryDark} />
          </View>
          <View style={{ flex: 1, minWidth: 0 }}>
            <Text style={styles.mockTitle}>Timed mixed practice</Text>
              <Text style={styles.mockSub}>Timed mixed practice across all topics in this course.</Text>
            <Text style={styles.mockStats}>
              {mocks.count === 0
                ? 'No mocks taken yet'
                : `${mocks.count} taken · latest ${mocks.latest_percentage}%`}
            </Text>
          </View>
          <Ionicons name="chevron-forward" size={20} color={colors.textMuted} />
        </Pressable>
      </ScrollView>

      <Modal visible={showInfo} transparent animationType="fade" onRequestClose={() => setShowInfo(false)}>
        <Pressable style={styles.backdrop} onPress={() => setShowInfo(false)}>
          <Pressable style={styles.sheet} onPress={() => {}}>
            <View style={styles.sheetHead}>
              <Text style={styles.sheetTitle}>How progress works</Text>
              <Pressable onPress={() => setShowInfo(false)} hitSlop={8}>
                <Ionicons name="close" size={22} color={colors.textMuted} />
              </Pressable>
            </View>
            {INFO_POINTS.map((p, i) => (
              <View key={i} style={styles.point}>
                <View style={styles.dot} />
                <Text style={styles.pointText}>{p}</Text>
              </View>
            ))}
          </Pressable>
        </Pressable>
      </Modal>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  content: {
    paddingHorizontal: spacing.lg,
    paddingBottom: spacing.xxl,
    paddingTop: spacing.xs,
    width: '100%',
    maxWidth: 600,
    alignSelf: 'center',
  },
  topbar: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', height: 40 },
  chev: {
    width: 38,
    height: 38,
    borderRadius: radius.pill,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
  },
  info: { width: 38, height: 38, alignItems: 'center', justifyContent: 'center' },
  heading: { fontSize: font.h1, fontWeight: '600', color: colors.text, marginTop: spacing.md },
  subtitle: { fontSize: font.body, fontWeight: '400', color: colors.textMuted, marginTop: spacing.xs },
  // Mock test sits in its own card, separate from the topic list, and deliberately
  // has no progress bar.
  mockCard: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.md,
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: radius.lg,
    paddingVertical: 18,
    paddingHorizontal: spacing.lg,
    marginTop: spacing.lg,
  },
  mockIcon: {
    width: 46,
    height: 46,
    borderRadius: 14,
    backgroundColor: colors.greenSoft,
    alignItems: 'center',
    justifyContent: 'center',
  },
  mockTitle: { fontSize: 20, fontWeight: '600', color: colors.text },
  mockSub: { fontSize: font.small, fontWeight: '400', color: colors.textMuted, marginTop: 2 },
  mockStats: { fontSize: font.small, fontWeight: '400', color: colors.primaryDark, marginTop: 8 },
  overallWrap: { marginTop: spacing.lg, marginBottom: spacing.xl },
  error: { color: colors.danger, fontSize: font.small, marginBottom: spacing.md },
  card: {
    backgroundColor: colors.surface,
    borderRadius: radius.xl,
    borderWidth: 1,
    borderColor: colors.border,
    paddingHorizontal: spacing.lg,
  },
  divider: { height: 1, backgroundColor: colors.divider },
  backdrop: {
    flex: 1,
    backgroundColor: 'rgba(15,23,42,0.35)',
    alignItems: 'center',
    justifyContent: 'center',
    padding: spacing.xl,
  },
  sheet: {
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    padding: spacing.xl,
    width: '100%',
    maxWidth: 420,
    gap: spacing.sm,
  },
  sheetHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: spacing.sm },
  sheetTitle: { fontSize: font.h3, fontWeight: '600', color: colors.text },
  point: { flexDirection: 'row', gap: spacing.sm, alignItems: 'flex-start', paddingVertical: 5 },
  dot: { width: 7, height: 7, borderRadius: 4, backgroundColor: colors.primary, marginTop: 7 },
  pointText: { flex: 1, fontSize: font.small, color: colors.text, lineHeight: 21 },
});
