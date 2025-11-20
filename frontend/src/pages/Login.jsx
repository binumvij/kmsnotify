import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { loginUser } from '../api/endpoints';
import { Car } from 'lucide-react';

export default function Login() {
    const [username, setUsername] = useState('');
    const [loading, setLoading] = useState(false);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            await loginUser(username);
            // In a real app, save user info/token
            navigate('/dashboard');
        } catch (error) {
            console.error("Login failed", error);
            alert("Login failed. Ensure backend is running.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center bg-background p-4">
            <div className="w-full max-w-md space-y-8">
                <div className="text-center">
                    <div className="mx-auto h-16 w-16 bg-primary/20 rounded-2xl flex items-center justify-center mb-4">
                        <Car className="h-10 w-10 text-primary" />
                    </div>
                    <h2 className="text-3xl font-bold tracking-tight text-white">Start Your Engine</h2>
                    <p className="mt-2 text-sm text-gray-400">Enter your username to access your garage</p>
                </div>

                <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
                    <div className="rounded-md shadow-sm -space-y-px">
                        <div>
                            <label htmlFor="username" className="sr-only">Username</label>
                            <input
                                id="username"
                                name="username"
                                type="text"
                                required
                                className="relative block w-full rounded-lg border-0 bg-surface py-3 px-4 text-white placeholder-gray-500 focus:ring-2 focus:ring-primary focus:outline-none sm:text-sm"
                                placeholder="Username (e.g. demo_user)"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                            />
                        </div>
                    </div>

                    <div>
                        <button
                            type="submit"
                            disabled={loading}
                            className="group relative flex w-full justify-center rounded-lg bg-primary py-3 px-4 text-sm font-semibold text-white hover:bg-primary/90 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 focus:ring-offset-background disabled:opacity-50 transition-all"
                        >
                            {loading ? 'Ignition...' : 'Enter Garage'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
