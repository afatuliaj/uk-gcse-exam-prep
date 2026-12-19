import {
  AnswerResponse,
  MarkingRequest,
  MockSummary,
  Progress,
  Question,
  Subject,
  SubjectDetails,
  Topic,
} from '../types';

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? (process.env.NODE_ENV === 'production' ? '' : 'http://localhost:8000');

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}/api${path}`, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    ...init,
  });
  if (!res.ok) {
    const data = await res.json().catch(() => null);
    throw new Error(typeof data?.detail === 'string' ? data.detail : `Request failed (${res.status}). Please retry.`);
  }
  return (await res.json()) as T;
}

export const api = {
  session: () => req<{ required: boolean; authenticated: boolean }>('/auth/session'),
  login: (password: string) => req<{ authenticated: boolean }>('/auth/login', { method: 'POST', body: JSON.stringify({ password }) }),
  logout: () => req('/auth/logout', { method: 'POST' }),
  markingRequests: () => req<{ requests: MarkingRequest[] }>('/marking/requests'),
  markingRequest: (id: string) => req<AnswerResponse>(`/marking/requests/${encodeURIComponent(id)}`),
  subjectsAvailable: () => req<{ subjects: string[] }>('/subjects/available'),

  subjectDetails: (name: string) =>
    req<SubjectDetails>(`/subjects/${encodeURIComponent(name)}/details`),

  createSubject: (body: { name: string; exam_board: string; year_group: string }) =>
    req<Subject>('/subjects', { method: 'POST', body: JSON.stringify(body) }),

  topics: (subjectId: string) => req<{ topics: Topic[] }>(`/subjects/${subjectId}/topics`),

  questions: (topicId: string, limit = 10) =>
    req<{ questions: Question[] }>(`/topics/${topicId}/questions?limit=${limit}`),

  submitAnswer: (body: {
    question_id: string;
    topic_id: string;
    user_answer: string;
    /** Multi-part questions send one answer per lettered part. */
    part_answers?: Record<string, string>;
  }) => req<AnswerResponse>('/answers/submit', { method: 'POST', body: JSON.stringify(body) }),

  progress: (topicId: string) => req<Progress>(`/progress/${topicId}`),

  mockSummary: (subjectId: string) => req<MockSummary>(`/mocks/${subjectId}`),

  completeMock: (body: { subject_id: string; score: number; total_marks: number }) =>
    req<{ status: string }>('/mocks/complete', { method: 'POST', body: JSON.stringify(body) }),

  completeSession: (body: {
    topic_id: string;
    total_questions: number;
    correct_answers: number;
    total_marks: number;
    marks_earned: number;
  }) =>
    req<{ status: string; message: string }>('/practice/complete', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
};
