import { ReactNode, useEffect, useState } from 'react';
import { ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { api } from '../api/client';
import { colors, font, radius, spacing } from '../theme';
import { Button, Loading } from './ui';

export function PasswordGate({ children }: { children: ReactNode }) {
  const [state, setState] = useState<'loading' | 'login' | 'ready' | 'error'>('loading');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function check() {
    setState('loading');
    try { setState((await api.session()).authenticated ? 'ready' : 'login'); }
    catch { setState('error'); }
  }
  useEffect(() => { check(); }, []);
  async function login() {
    setBusy(true); setError('');
    try { await api.login(password); setPassword(''); setState('ready'); }
    catch (error: any) { setError(String(error.message || error)); }
    finally { setBusy(false); }
  }
  if (state === 'ready') return <>{children}</>;
  if (state === 'loading') return <Loading label="Opening your study space..." />;
  return <SafeAreaView style={styles.safe}><ScrollView contentContainerStyle={styles.content}>
    <View style={styles.box}>
      <Text style={styles.title}>Your study space</Text>
      <Text style={styles.text}>{state === 'error' ? 'The study app could not connect. Please try again.' : 'Enter your password to practise and view your marks.'}</Text>
      {state === 'error' ? <Button label="Retry connection" onPress={check} /> : <>
        <TextInput accessibilityLabel="Study app password" secureTextEntry autoComplete="current-password" value={password} onChangeText={setPassword} editable={!busy} onSubmitEditing={() => { if (password && !busy) login(); }} placeholder="Password" style={styles.input} />
        {!!error && <Text style={{ color: colors.danger }}>{error}</Text>}
        <Button label={busy ? 'Signing in...' : 'Sign in'} onPress={login} disabled={!password || busy} />
      </>}
    </View>
  </ScrollView></SafeAreaView>;
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: colors.bg },
  content: { flexGrow: 1, justifyContent: 'center', alignItems: 'center', padding: spacing.xl },
  box: { width: '100%', maxWidth: 440, gap: spacing.lg, padding: spacing.xl, backgroundColor: colors.surface, borderWidth: 1, borderColor: colors.border, borderRadius: radius.lg },
  title: { color: colors.text, fontSize: font.h1, fontWeight: '600' },
  text: { color: colors.textMuted, fontSize: font.body, lineHeight: 24 },
  input: { padding: spacing.md, borderWidth: 1, borderColor: colors.border, borderRadius: radius.md, color: colors.text, fontSize: font.body },
});
