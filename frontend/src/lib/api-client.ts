import axios from 'axios';

/**
 * The one HTTP client for our backend.
 * - Sends the PLANX_SESSION cookie with every request (withCredentials).
 * - Copies the XSRF-TOKEN cookie into the X-XSRF-TOKEN header, which Spring Security checks on POST/PUT/DELETE.
 *   axios only does this for our own origin, so the token never goes to another site.
 */
export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true,
  xsrfCookieName: 'XSRF-TOKEN',
  xsrfHeaderName: 'X-XSRF-TOKEN',
});
