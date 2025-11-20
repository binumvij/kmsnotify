import { Outlet, Link, useNavigate } from 'react-router-dom';
import { Car, LogOut } from 'lucide-react';

export default function Layout() {
    const navigate = useNavigate();

    const handleLogout = () => {
        // In a real app, clear tokens here
        navigate('/login');
    };

    return (
        <div className="min-h-screen bg-background text-white font-sans">
            <nav className="border-b border-surface bg-surface/50 backdrop-blur-md sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex items-center justify-between h-16">
                        <Link to="/dashboard" className="flex items-center space-x-2">
                            <div className="bg-primary/20 p-2 rounded-lg">
                                <Car className="h-6 w-6 text-primary" />
                            </div>
                            <span className="text-xl font-bold tracking-tight">KMS<span className="text-primary">Notify</span></span>
                        </Link>
                        <button
                            onClick={handleLogout}
                            className="p-2 hover:bg-white/5 rounded-full transition-colors"
                        >
                            <LogOut className="h-5 w-5 text-gray-400 hover:text-white" />
                        </button>
                    </div>
                </div>
            </nav>
            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <Outlet />
            </main>
        </div>
    );
}
