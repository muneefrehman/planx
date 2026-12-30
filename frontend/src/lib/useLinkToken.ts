import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router';

/**
 * The token from a link in an e-mail, which ends with "#token=...". Null if there is none.
 * Also removes it from the address bar and the browser history. From then on it's only in memory.
 */
export function useLinkToken(): string | null {
  const { hash, pathname } = useLocation();
  const navigate = useNavigate();
  const hashToken = new URLSearchParams(hash.slice(1)).get('token');
  const [token, setToken] = useState(hashToken);

  // A newer link was opened in the same tab
  if (hashToken && hashToken !== token) {
    setToken(hashToken);
  }

  useEffect(() => {
    if (hashToken) {
      navigate(pathname, { replace: true });
    }
  }, [hashToken, pathname, navigate]);

  return token;
}
