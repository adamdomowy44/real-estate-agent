export interface FastApiValidationItem {
  type?: string;
  loc: Array<string | number>;
  msg: string;
  input?: unknown;
}

export interface ParsedApiError {
  status: number;
  formError: string | null;
  fieldErrors: Record<string, string>;
}

export class ApiError extends Error {
  readonly status: number;
  readonly payload: unknown;

  constructor(status: number, message: string, payload: unknown) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.payload = payload;
  }
}

/**
 * Maps FastAPI HTTPValidationError (422) and ErrorResponse (401/403/404/409/500)
 * payloads into Tabler form field errors (.is-invalid / .invalid-feedback) and top-level alerts.
 */
export function parseFastApiError(err: unknown): ParsedApiError {
  if (!(err instanceof ApiError)) {
    return {
      status: 0,
      formError: err instanceof Error ? err.message : 'Network error. Please retry.',
      fieldErrors: {}
    };
  }

  const fieldErrors: Record<string, string> = {};
  const payload = err.payload as { detail?: string | FastApiValidationItem[] } | null;

  if (err.status === 422 && Array.isArray(payload?.detail)) {
    const topLevel: string[] = [];
    for (const issue of payload.detail) {
      const lastSegment = issue.loc?.[issue.loc.length - 1];
      if (typeof lastSegment === 'string' && lastSegment !== 'body') {
        fieldErrors[lastSegment] = issue.msg;
      } else {
        topLevel.push(issue.msg);
      }
    }
    return {
      status: 422,
      formError: topLevel.length > 0 ? topLevel.join(' ') : null,
      fieldErrors
    };
  }

  const detailText =
    typeof payload?.detail === 'string'
      ? payload.detail
      : err.message || `Request failed with HTTP ${err.status}.`;

  return {
    status: err.status,
    formError: detailText,
    fieldErrors
  };
}
