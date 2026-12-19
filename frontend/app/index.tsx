import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { useEffect, useState } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button, Card } from '../src/components/ui';
import { api } from '../src/api/client';
import { colors, font, radius, spacing } from '../src/theme';

const FEATURES = [
  {
    icon: 'document-text-outline',
    title: 'Practice by exam board',
    body: 'Original questions organised around your course topics.',
  },
  {
    icon: 'checkmark-done-outline',
    title: 'Instant deterministic marking',
    body: 'Automatic maths and science marking with worked explanations and diagram support.',
  },
  {
    icon: 'trending-up-outline',
    title: 'Track your progress',
    body: 'Marks earned, accuracy and sessions for every topic.',
  },
] as const;

export default function Home() {
  const router = useRouter();
  const [authRequired, setAuthRequired] = useState(false);

  useEffect(() => {
    api.session().then((s) => setAuthRequired(!!s.required)).catch(() => setAuthRequired(false));
  }, []);

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.hero}>
          <View style={styles.badge}>
            <Ionicons name="school" size={30} color={colors.white} />
          </View>
          <Text style={styles.title}>GCSE & A-Level Practice</Text>
          <Text style={styles.subtitle}>
            Practise course topics, review your answers and track progress.
          </Text>
        </View>

        <View style={{ gap: spacing.md }}>
          {FEATURES.map((f) => (
            <Card key={f.title} style={styles.feature}>
              <View style={styles.featureIcon}>
                <Ionicons name={f.icon} size={20} color={colors.primary} />
              </View>
              <View style={{ flex: 1 }}>
                <Text style={styles.featureTitle}>{f.title}</Text>
                <Text style={styles.featureBody}>{f.body}</Text>
              </View>
            </Card>
          ))}
        </View>

        <Button label="Get started" onPress={() => router.push('/subject-select')} />
        {authRequired ? (
          <Button label="Sign out" variant="ghost" onPress={async () => { await api.logout(); if (typeof window !== 'undefined') window.location.reload(); }} />
        ) : null}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  content: { padding: spacing.xl, gap: spacing.xl, flexGrow: 1, justifyContent: 'center', width: '100%', maxWidth: 600, alignSelf: 'center' },
  hero: { alignItems: 'center', gap: spacing.sm },
  badge: {
    width: 64,
    height: 64,
    borderRadius: radius.xl,
    backgroundColor: colors.primary,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: spacing.sm,
  },
  title: { fontSize: font.h1, fontWeight: '600', color: colors.text, textAlign: 'center' },
  subtitle: {
    fontSize: font.body,
    color: colors.textMuted,
    textAlign: 'center',
    paddingHorizontal: spacing.md,
    lineHeight: 22,
  },
  feature: { flexDirection: 'row', alignItems: 'center', gap: spacing.md },
  featureIcon: {
    width: 40,
    height: 40,
    borderRadius: radius.md,
    backgroundColor: colors.primarySoft,
    alignItems: 'center',
    justifyContent: 'center',
  },
  featureTitle: { fontSize: font.body, fontWeight: '600', color: colors.text },
  featureBody: { fontSize: font.small, color: colors.textMuted, marginTop: 2 },
});
