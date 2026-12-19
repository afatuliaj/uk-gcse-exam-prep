import { Text, View } from 'react-native';
import { colors, font, spacing } from '../theme';

export function MarkingHandoff() {
  return <View style={{ gap: spacing.sm }}>
    <Text style={{ fontSize: font.body, fontWeight: '600', color: colors.text }}>Saved to the review inbox</Text>
    <Text style={{ fontSize: font.body, lineHeight: 24, color: colors.textMuted }}>Your extended answer has been saved in the marking inbox for manual review via the authenticated admin endpoint.</Text>
    <Text style={{ fontSize: font.small, lineHeight: 21, color: colors.textMuted }}>Marks appear here once reviewed. No external LLM API credits are used.</Text>
  </View>;
}
