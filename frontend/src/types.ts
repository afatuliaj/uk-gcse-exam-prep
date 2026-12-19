export type QuestionType = 'mcq' | 'calculation' | 'structured' | 'extended' | 'short_answer';

export interface DiagramSpec {
  type: string; // 'rectangle' | 'right_triangle' | 'circle' | ...
  params: Record<string, any>;
}

/** Practice-safe question shape (answers + mark scheme are hidden by the backend). */
export interface Question {
  id: string;
  topic_id: string;
  question_text: string;
  question_type: QuestionType;
  options?: string[] | null;
  marks: number;
  self_mark?: boolean;
  difficulty?: string;
  calculator_required?: boolean;
  subcategory?: string | null;
  diagram_kind?: string | null;
  diagram_spec?: DiagramSpec | null;
  diagram_description?: string | null;
  /** Lettered parts of a multi-part exam question, each answered in its own box. */
  parts?: QuestionPart[] | null;
}

export interface QuestionPart {
  label: string;
  text: string;
  marks: number;
  question_type: QuestionType;
  options?: string[] | null;
}

export interface PartResult {
  label: string;
  score: number;
  max_marks: number;
  is_correct: boolean;
  feedback: string;
  correct_answer: string;
}

export interface Progress {
  topic_id: string;
  questions_attempted: number;
  questions_correct: number;
  total_score: number;
  sessions_completed: number;
  last_session?: string | null;
  accuracy_percentage?: number;
  average_score?: number;
}

export interface Topic {
  id: string;
  name: string;
  subject_id: string;
  description?: string;
  total_questions: number;
  total_marks: number;
  subcategories?: string[];
  questions_generated: boolean;
  subtopics_total?: number;
  subtopics_mastered?: number;
  mastery_percentage?: number;
  progress?: Progress | null;
}

export interface Subject {
  id: string;
  name: string;
  exam_board: string;
  year_group: string;
  topics: string[];
}

export interface MarkingPoint {
  text: string;
  marks: number;
  feedback?: string | null;
}

export interface AnswerResult {
  marking_method?: 'chat' | 'automatic';
  strengths?: string[];
  improvements?: string[];
  is_correct: boolean;
  score: number;
  feedback: string;
  correct_answer: string;
  max_marks?: number;
  self_assess?: boolean;
  model_answer?: string;
  marking_points?: MarkingPoint[];
  /** Per-part breakdown, returned for multi-part questions. */
  parts?: PartResult[];
}

export interface BoardEntry {
  topics: string[];
  assessment_structure: Record<string, any>;
}

export interface PendingMarking {
  pending_marking: true;
  request_id: string;
  marking_method: 'chat';
  marking_error?: string;
}

export type AnswerResponse = AnswerResult | PendingMarking;

export interface MarkingRequest {
  request_id: string;
  created_at: string;
  subject: string;
  level: string;
  board: string;
  topic: string;
  question_text: string;
  student_answer: string;
  max_marks: number;
  response: AnswerResponse;
}

export interface SubjectDetails {
  name: string;
  year_groups: Record<string, Record<string, BoardEntry>>;
}

export interface MockSummary {
  count: number;
  latest_score?: number | null;
  latest_total?: number | null;
  latest_percentage: number | null;
  best_percentage?: number | null;
}
