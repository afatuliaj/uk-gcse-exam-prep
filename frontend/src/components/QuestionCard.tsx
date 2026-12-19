import React from 'react';
import { Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

import { normalizeText, RichText, splitQuestion } from '../format';
import { colors, font, radius, spacing } from '../theme';
import { PartResult, Question } from '../types';
import { DiagramSvg } from './DiagramSvg';

// "Not to scale" belongs on shape figures only. A coordinate grid, graph, circuit
// or Punnett square is either an accurate plot or a schematic, so the note is wrong there.
const NOT_TO_SCALE = new Set(['rectangle', 'right_triangle', 'triangle', 'circle', 'cuboid', 'sector', 'polygon', 'angle']);

function optionLetter(s: string): string | null {
  const m = /^\s*([A-Da-d])\b/.exec(s || '');
  return m ? m[1].toUpperCase() : null;
}

function matchesCorrect(option: string, correct?: string): boolean {
  if (!correct) return false;
  if (option.trim() === correct.trim()) return true;
  const a = optionLetter(option);
  const b = optionLetter(correct);
  return !!a && a === b;
}

// Each board captions its figures differently in the real papers: AQA prints
// "Not drawn accurately" beside each one, OCR prints "Not to scale", and Edexcel
// puts a single blanket rubric on the cover instead of labelling each figure.
function figureCaption(board?: string): string | null {
  const b = (board || '').toLowerCase();
  if (b.includes('aqa')) return 'Not drawn\naccurately';
  if (b.includes('edexcel')) return null;
  return 'Not to\nscale';
}

export function QuestionCard({
  question,
  value,
  onChange,
  locked,
  correctAnswer,
  board,
  partAnswers,
  onPartChange,
  partResults,
}: {
  question: Question;
  value: string;
  onChange: (v: string) => void;
  locked: boolean;
  correctAnswer?: string;
  board?: string;
  /** Multi-part questions keep one answer per lettered part. */
  partAnswers?: Record<string, string>;
  onPartChange?: (label: string, v: string) => void;
  partResults?: PartResult[];
}) {
  const isMcq = question.question_type === 'mcq' && !!question.options?.length;
  const parts = question.parts ?? [];
  const isMultiPart = parts.length > 0;
  const { stem, formula, prompt } = splitQuestion(question.question_text);

  return (
    <View style={styles.card}>
      <View style={styles.head}>
        <Text style={styles.sect}>{question.subcategory ?? ' '}</Text>
        <Text style={styles.marks}>
          {question.marks} mark{question.marks === 1 ? '' : 's'}
        </Text>
      </View>

      <RichText text={stem} style={styles.stem} />

      {formula ? <Text style={styles.formula}>{normalizeText(formula)}</Text> : null}

      {question.diagram_spec ? (
        <View style={styles.figRow}>
          <DiagramSvg spec={question.diagram_spec} />
          {NOT_TO_SCALE.has(question.diagram_spec.type) && figureCaption(board) ? (
            <Text style={styles.nts}>{figureCaption(board)}</Text>
          ) : null}
        </View>
      ) : null}

      {question.calculator_required ? (
        <View style={styles.calcRow}>
          <Ionicons name="calculator-outline" size={15} color={colors.textMuted} />
          <Text style={styles.calc}>Calculator allowed</Text>
        </View>
      ) : null}

      {prompt ? <RichText text={prompt} style={styles.prompt} /> : null}

      {isMultiPart ? (
        <View style={styles.parts}>
          {parts.map((part) => {
            const res = partResults?.find((r) => r.label === part.label);
            const partMcq = part.question_type === 'mcq' && !!part.options?.length;
            return (
              <View key={part.label} style={styles.part}>
                <View style={styles.partHead}>
                  <Text style={styles.partLabel}>{part.label}</Text>
                  <View style={{ flex: 1 }}>
                    <RichText text={part.text} style={styles.partText} />
                  </View>
                  <Text style={styles.partMarks}>
                    [{part.marks}]
                  </Text>
                </View>

                {partMcq ? (
                  <View style={styles.partOptions}>
                    {part.options!.map((opt) => {
                      const selected = (partAnswers?.[part.label] ?? '') === opt;
                      const showCorrect = locked && res && matchesCorrect(opt, res.correct_answer);
                      const showWrong = locked && selected && !showCorrect;
                      return (
                        <Pressable
                          key={opt}
                          disabled={locked}
                          onPress={() => onPartChange?.(part.label, opt)}
                          style={[
                            styles.option,
                            selected && styles.optionSel,
                            showCorrect && styles.optionCorrect,
                            showWrong && styles.optionWrong,
                          ]}
                        >
                          <Text style={styles.optionText}>{normalizeText(opt)}</Text>
                        </Pressable>
                      );
                    })}
                  </View>
                ) : (
                  <TextInput
                    value={partAnswers?.[part.label] ?? ''}
                    onChangeText={(v) => onPartChange?.(part.label, v)}
                    editable={!locked}
                    placeholder="Answer"
                    placeholderTextColor={colors.textMuted}
                    style={[
                      styles.partInput,
                      locked && { backgroundColor: colors.surfaceAlt },
                      locked && res?.is_correct && styles.inputCorrect,
                      locked && res && !res.is_correct && styles.inputWrong,
                    ]}
                  />
                )}

                {locked && res ? (
                  <Text style={[styles.partFeedback, res.is_correct ? styles.fbGood : styles.fbBad]}>
                    {res.score}/{res.max_marks} · {res.feedback}
                  </Text>
                ) : null}
              </View>
            );
          })}
        </View>
      ) : isMcq ? (
        <View style={styles.options}>
          {question.options!.map((opt) => {
            const selected = value === opt;
            const showCorrect = locked && matchesCorrect(opt, correctAnswer);
            const showWrong = locked && selected && !showCorrect;
            return (
              <Pressable
                key={opt}
                disabled={locked}
                onPress={() => onChange(opt)}
                style={[
                  styles.option,
                  selected && styles.optionSel,
                  showCorrect && styles.optionCorrect,
                  showWrong && styles.optionWrong,
                ]}
              >
                <Text style={styles.optionText}>{normalizeText(opt)}</Text>
              </Pressable>
            );
          })}
        </View>
      ) : (
        <TextInput
          value={value}
          onChangeText={onChange}
          editable={!locked}
          placeholder="Type your answer"
          placeholderTextColor={colors.textMuted}
          style={[styles.input, question.question_type === 'extended' && styles.essayInput, locked && { backgroundColor: colors.surfaceAlt }]}
          multiline={question.question_type === 'structured' || question.question_type === 'extended'}
        />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.surface,
    borderRadius: radius.xl,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.xl,
  },
  head: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: spacing.md },
  sect: { fontSize: 11, fontWeight: '600', letterSpacing: 0.7, textTransform: 'uppercase', color: colors.textMuted },
  marks: { fontSize: font.tiny, color: colors.textMuted },
  stem: { fontSize: 17, color: colors.text, lineHeight: 25 },
  formula: {
    fontSize: 21,
    color: colors.text,
    textAlign: 'center',
    marginVertical: spacing.md,
    fontFamily: 'Georgia, serif',
    letterSpacing: 0.5,
  },
  figRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: spacing.md, marginVertical: spacing.md },
  nts: { fontSize: font.tiny, color: colors.textMuted },
  calcRow: { flexDirection: 'row', alignItems: 'center', gap: 6, marginTop: spacing.sm },
  calc: { fontSize: font.tiny, color: colors.textMuted },
  prompt: { fontSize: 17, color: colors.text, marginTop: spacing.md, lineHeight: 25 },
  options: { gap: spacing.sm, marginTop: spacing.lg },
  option: {
    borderWidth: 1.5,
    borderColor: colors.border,
    borderRadius: radius.md,
    paddingVertical: 14,
    paddingHorizontal: spacing.lg,
    backgroundColor: colors.surface,
  },
  optionSel: { borderColor: colors.primary, backgroundColor: colors.primarySoft },
  optionCorrect: { borderColor: colors.green, backgroundColor: colors.greenSoft },
  optionWrong: { borderColor: colors.red, backgroundColor: colors.redSoft },
  optionText: { fontSize: font.body, color: colors.text },
  input: {
    borderWidth: 1.5,
    borderColor: colors.border,
    borderRadius: radius.md,
    paddingVertical: 14,
    paddingHorizontal: spacing.lg,
    fontSize: font.body,
    color: colors.text,
    marginTop: spacing.lg,
    minHeight: 52,
    backgroundColor: colors.surface,
  },
  // --- multi-part questions ---
  essayInput: { minHeight: 240, textAlignVertical: 'top', lineHeight: 24 },
  parts: { marginTop: spacing.lg, gap: spacing.xl },
  part: { gap: spacing.sm },
  partHead: { flexDirection: 'row', alignItems: 'flex-start', gap: spacing.sm },
  partLabel: { fontSize: 17, fontWeight: '600', color: colors.text, minWidth: 30 },
  partText: { fontSize: 17, color: colors.text, lineHeight: 25 },
  partMarks: { fontSize: font.small, color: colors.textMuted, paddingTop: 3 },
  partOptions: { gap: spacing.sm, marginTop: spacing.xs, marginLeft: 30 },
  partInput: {
    borderWidth: 1.5,
    borderColor: colors.border,
    borderRadius: radius.md,
    paddingVertical: 12,
    paddingHorizontal: spacing.lg,
    fontSize: font.body,
    color: colors.text,
    minHeight: 48,
    backgroundColor: colors.surface,
    marginLeft: 30,
  },
  inputCorrect: { borderColor: colors.green, backgroundColor: colors.greenSoft },
  inputWrong: { borderColor: colors.red, backgroundColor: colors.redSoft },
  partFeedback: { fontSize: font.small, marginLeft: 30 },
  fbGood: { color: colors.primaryDark },
  fbBad: { color: colors.red },
});
