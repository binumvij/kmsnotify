import api from './client';

export const loginUser = async (username) => {
    const response = await api.post('/auth/login', null, { params: { username } });
    return response.data;
};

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

export const getReminders = async (vehicleId) => {
    const response = await api.get(`/vehicles/${vehicleId}/reminders`);
    return response.data;
};

export const createReminder = async (vehicleId, data) => {
    const response = await api.post(`/vehicles/${vehicleId}/reminders`, data);
    return response.data;
};

export const addReading = async (vehicleId, reading) => {
    const response = await api.post(`/vehicles/${vehicleId}/log`, { reading });
    return response.data;
};
