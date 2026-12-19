import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { api } from '../src/api/client';
import { AiFeedback } from '../src/components/AiFeedback';
import { MarkingHandoff } from '../src/components/MarkingHandoff';
import { Button, Card, ScreenHeader } from '../src/components/ui';
import { MarkingRequest } from '../src/types';
import { colors, font, spacing } from '../src/theme';

export default function Marking() {
  const router = useRouter();
  const [requests, setRequests] = useState<MarkingRequest[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  useFocusEffect(useCallback(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        const result = await api.markingRequests();
        if (active) { setRequests(result.requests); setError(''); }
      } catch (error: any) {
        if (active) setError(String(error.message || error));
      } finally {
        if (active) { setLoading(false); timer = setTimeout(poll, 3000); }
      }
    }
    poll();
    return () => { active = false; clearTimeout(timer); };
  }, []));
  const pending = requests.filter(request => 'pending_marking' in request.response).length;
  return <SafeAreaView style={styles.safe}>
    <ScrollView contentContainerStyle={styles.content}>
      <ScreenHeader title="Saved answers" subtitle="Manual review inbox for extended answers" onBack={() => router.back()} />
      {pending > 0 && <Card><MarkingHandoff /></Card>}
      <Text style={styles.text}>{loading ? 'Loading saved answers...' : `${pending} awaiting marking · ${requests.length - pending} marked`}</Text>
      {!!error && <Text style={{ color: colors.danger }}>{error}</Text>}
      {!loading && !requests.length && <Text style={styles.text}>Your submitted written answers will appear here.</Text>}
      {requests.map(request => <Card key={request.request_id} style={{ gap: spacing.md }}>
        <Text style={styles.label}>{request.subject} · {request.board} · {request.topic}</Text>
        <Text style={styles.text}>{request.question_text}</Text>
        <Text style={styles.label}>Your answer</Text>
        <Text style={styles.text}>{request.student_answer}</Text>
        {'pending_marking' in request.response
          ? <Text style={styles.text}>{request.response.marking_error || 'Awaiting review in the marking inbox. No score recorded yet.'}</Text>
          : <AiFeedback result={request.response} />}
      </Card>)}
      <View><Button label="Choose a course" onPress={() => router.push('/subject-select')} variant="ghost" /></View>
    </ScrollView>
  </SafeAreaView>;
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  content: { padding: spacing.lg, gap: spacing.lg, width: '100%', maxWidth: 680, alignSelf: 'center' },
  label: { color: colors.text, fontSize: font.body, fontWeight: '600' },
  text: { color: colors.text, fontSize: font.body, lineHeight: 24 },
});
