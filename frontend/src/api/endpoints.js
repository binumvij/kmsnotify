import api from './client';

// Authentication endpoints
export const loginUser = async (username, password) => {
    const response = await api.post('/auth/login', { username, password });
    return response.data;
};

export const registerUser = async (username, password, email = '', firstName = '', lastName = '') => {
    const response = await api.post('/auth/register', {
        username,
        password,
        email,
        first_name: firstName,
        last_name: lastName
    });
    return response.data;
};

export const logoutUser = async () => {
    const refreshToken = localStorage.getItem('refresh_token');
    if (refreshToken) {
        await api.post('/auth/logout', { refresh: refreshToken });
    }
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
};

export const getCurrentUser = async () => {
    const response = await api.get('/auth/me');
    return response.data;
};

export const requestPasswordReset = async (email) => {
    const response = await api.post('/auth/password-reset', { email });
    return response.data;
};

export const confirmPasswordReset = async (uid, token, newPassword) => {
    const response = await api.post('/auth/password-reset/confirm', {
        uid,
        token,
        new_password: newPassword
    });
    return response.data;
};

// Vehicle endpoints
export const getVehicles = async () => {
    const response = await api.get('/vehicles');
    return response.data;
};

export const createVehicle = async (data) => {
    const response = await api.post('/vehicles', data);
    return response.data;
};

export const getVehicle = async (id) => {
    const response = await api.get(`/vehicles/${id}`);
    return response.data;
};

export const updateVehicle = async (id, data) => {
    const response = await api.put(`/vehicles/${id}`, data);
    return response.data;
};

export const deleteVehicle = async (id) => {
    const response = await api.delete(`/vehicles/${id}`);
    return response.data;
};

// Reminder endpoints
export const getReminders = async (vehicleId) => {
    const response = await api.get(`/vehicles/${vehicleId}/reminders`);
    return response.data;
};

export const createReminder = async (vehicleId, data) => {
    const response = await api.post(`/vehicles/${vehicleId}/reminders`, data);
    return response.data;
};

export const updateReminder = async (vehicleId, reminderId, data) => {
    const response = await api.put(`/vehicles/${vehicleId}/reminders/${reminderId}`, data);
    return response.data;
};

export const deleteReminder = async (vehicleId, reminderId) => {
    const response = await api.delete(`/vehicles/${vehicleId}/reminders/${reminderId}`);
    return response.data;
};

// Odometer log endpoints
export const addReading = async (vehicleId, reading) => {
    const response = await api.post(`/vehicles/${vehicleId}/log`, { reading });
    return response.data;
};

export const getLogs = async (vehicleId) => {
    const response = await api.get(`/vehicles/${vehicleId}/logs`);
    return response.data;
};

// Dashboard endpoints
export const getDashboardStats = async () => {
    const response = await api.get('/dashboard/stats');
    return response.data;
};

export const getDueReminders = async () => {
    const response = await api.get('/dashboard/due-reminders');
    return response.data;
};

// Notes endpoints
export const getNotes = async (vehicleId) => {
    const response = await api.get(`/vehicles/${vehicleId}/notes`);
    return response.data;
};

export const createNote = async (vehicleId, data) => {
    const response = await api.post(`/vehicles/${vehicleId}/notes`, data);
    return response.data;
};

export const updateNote = async (vehicleId, noteId, data) => {
    const response = await api.put(`/vehicles/${vehicleId}/notes/${noteId}`, data);
    return response.data;
};

export const deleteNote = async (vehicleId, noteId) => {
    const response = await api.delete(`/vehicles/${vehicleId}/notes/${noteId}`);
    return response.data;
};
