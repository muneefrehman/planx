import axios from 'axios';

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true, // send the refresh-token cookie
  headers: {
    'Content-Type': 'application/json',
  },
});
