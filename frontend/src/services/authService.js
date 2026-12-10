import api, { setAccessToken } from './api';

/**
 * Authentication service.
 *
 * Connects to the existing FastAPI authentication endpoints.
 * The backend is responsible for password hashing and JWT creation.
 */

const authService = {
  /**
   * Register a new user.
   *
   * POST /auth/register
   *
   * Expected payload:
   * {
   *   full_name: string,
   *   email: string,
   *   password: string
   * }
   */
  async register(userData) {
    const payload = {
      full_name: userData.full_name.trim(),
      email: userData.email.trim().toLowerCase(),
      password: userData.password,
    };

    const response = await api.post('/auth/register', payload);

    return response.data;
  },

  /**
   * Authenticate a user.
   *
   * POST /auth/login
   *
   * FastAPI OAuth2PasswordRequestForm requires
   * application/x-www-form-urlencoded data.
   *
   * The backend expects username, not email.
   */
  async login(email, password) {
    const formData = new URLSearchParams();

    formData.append('username', email.trim().toLowerCase());
    formData.append('password', password);

    const response = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });

    const { access_token, token_type, user } = response.data;

    if (!access_token || token_type?.toLowerCase() !== 'bearer' || !user) {
      throw new Error('The server returned an invalid authentication response.');
    }

    setAccessToken(access_token);

    return {
      access_token,
      token_type,
      user,
    };
  },

  /**
   * Retrieve the authenticated user's profile.
   *
   * GET /auth/me
   *
   * Requires a valid Bearer token.
   */
  async getCurrentUser() {
    const response = await api.get('/auth/me');

    return response.data;
  },

  /**
   * Logout the current user.
   *
   * The backend currently does not expose a logout endpoint.
   * JWT authentication is therefore terminated client-side.
   */
  logout() {
    setAccessToken(null);
    localStorage.removeItem('ifa_user');
  },
};

export default authService;
