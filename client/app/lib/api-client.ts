const API_BASE = 'http://localhost:8000';

/**
 * Simplified ApiClient class for making API requests without auth or connection monitoring
 */
export class ApiClient {
  /**
   * Helper function to determine appropriate headers and body for different data types
   */
  private prepareRequestOptions(data?: unknown): { headers?: Record<string, string>; body?: BodyInit | null | undefined } {
    if (!data) {
      return { body: undefined };
    }

    // FormData: Let browser set Content-Type with boundary
    if (data instanceof FormData) {
      return { body: data };
    }

    // URLSearchParams: For form-encoded data
    if (data instanceof URLSearchParams) {
      return {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: data
      };
    }

    // Blob: For binary data
    if (data instanceof Blob) {
      return {
        headers: { 'Content-Type': 'application/octet-stream' },
        body: data
      };
    }

    // String: For plain text
    if (typeof data === 'string') {
      return {
        headers: { 'Content-Type': 'text/plain' },
        body: data
      };
    }

    // Default: JSON serialization
    return {
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    };
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers: {
          ...options.headers,
        },
      });

      if (!response.ok) {
        throw new Error(`API request failed: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      return result;
    } catch (error) {
      throw error;
    }
  }

  async get<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'GET' });
  }

  async post<T>(endpoint: string, data?: unknown): Promise<T> {
    const { headers, body } = this.prepareRequestOptions(data);
    return this.request<T>(endpoint, {
      method: 'POST',
      headers: headers,
      body: body,
    });
  }

  async put<T>(endpoint: string, data?: unknown): Promise<T> {
    const { headers, body } = this.prepareRequestOptions(data);
    return this.request<T>(endpoint, {
      method: 'PUT',
      headers: headers,
      body: body,
    });
  }

  async patch<T>(endpoint: string, data?: unknown): Promise<T> {
    const { headers, body } = this.prepareRequestOptions(data);
    return this.request<T>(endpoint, {
      method: 'PATCH',
      headers: headers,
      body: body,
    });
  }

  async delete<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'DELETE' });
  }
}

// Create a singleton instance
export const apiClient = new ApiClient();

export function getErrorMessage(error: unknown): string {
  // If it's a regular Error object
  if (error instanceof Error) {
    return error.message;
  }
  
  // If it's a string
  if (typeof error === 'string') {
    return error;
  }
  
  // Fallback
  return 'An unexpected error occurred';
} 