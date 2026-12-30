import { isAxiosError } from 'axios';

/** Error body of backend (ProblemDetail, RFC 9457). */
interface ProblemDetail {
  title?: string;
  detail?: string;
  status?: number;
  errors?: Record<string, string>;
}

/** The HTTP status of a failed request, or undefined if the backend wasn't reached. */
export function errorStatus(error: unknown): number | undefined {
  return isAxiosError(error) ? error.response?.status : undefined;
}

/** A German message for the user: the backend's text if there is one, otherwise the fallback. */
export function errorMessage(error: unknown, fallback: string): string {
  if (isAxiosError<ProblemDetail>(error)) {
    if (!error.response) {
      return 'Der Server ist nicht erreichbar. Bitte prüfen Sie Ihre Verbindung.';
    }
    const problem = error.response.data;
    if (problem?.errors) {
      const first = Object.values(problem.errors)[0];
      if (first) return first;
    }
    if (problem?.detail) return problem.detail;
  }
  return fallback;
}

/** The backend's messages per form field, e.g. { name: 'Bitte geben Sie einen Namen ein.' }. */
export function fieldErrors(error: unknown): Record<string, string> {
  return (isAxiosError<ProblemDetail>(error) && error.response?.data?.errors) || {};
}
