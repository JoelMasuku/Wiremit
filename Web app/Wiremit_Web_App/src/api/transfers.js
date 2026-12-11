// Send requests through the Vite proxy and surface API errors.
import axios from 'axios';

export async function request(path, options) {
  const unavailable = 'Could not reach Wiremit. Check that the Django API is running.';
  let response;
  try {
    response = await axios('/api' + path, { ...options, validateStatus: () => true });
  } catch (error) {
    if (axios.isCancel(error)) throw error;
    throw new Error(unavailable, { cause: error });
  }

  const { status, data } = response;
  if (status >= 200 && status < 300 && data && typeof data === 'object') return data;

  const details = data && typeof data === 'object' && Object.entries(data)
    .map(([field, message]) => field === 'detail' ? message : field + ': ' + message)
    .join(' ');
  throw new Error(details || unavailable);
}
