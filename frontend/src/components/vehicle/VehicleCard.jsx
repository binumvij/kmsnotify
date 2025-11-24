import { Link } from 'react-router-dom';
import { Car, Bike, AlertTriangle, CheckCircle } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { getReminders } from '../../api/endpoints';

export default function VehicleCard({ vehicle }) {
    // Fetch reminders to check status
    const { data: reminders } = useQuery({
        queryKey: ['reminders', vehicle.id],
        queryFn: () => getReminders(vehicle.id),
    });

    const hasDueReminders = reminders?.some(r => r.is_due);
    const hasNearingReminders = reminders?.some(r => !r.is_due && (r.next_due_km - vehicle.current_odometer <= 500));

    return (
        <Link
            to={`/vehicle/${vehicle.id}`}
            className="block group relative bg-surface rounded-xl p-6 hover:bg-surface/80 transition-all border border-transparent hover:border-primary/50"
        >
            <div className="flex justify-between items-start mb-4">
                <div className="p-3 bg-background rounded-lg group-hover:scale-110 transition-transform">
                    {vehicle.vehicle_type === 'BIKE' ? (
                        <Bike className="h-8 w-8 text-primary" />
                    ) : (
                        <Car className="h-8 w-8 text-primary" />
                    )}
                </div>
                <div className={`px-3 py-1 rounded-full text-xs font-medium flex items-center gap-1 ${hasDueReminders ? 'bg-danger/20 text-danger' :
                        hasNearingReminders ? 'bg-orange-500/20 text-orange-500' :
                            'bg-primary/20 text-primary'
                    }`}>
                    {hasDueReminders ? (
                        <><AlertTriangle className="h-3 w-3" /> Maintenance Due</>
                    ) : hasNearingReminders ? (
                        <><AlertTriangle className="h-3 w-3" /> Due Soon</>
                    ) : (
                        <><CheckCircle className="h-3 w-3" /> All Good</>
                    )}
                </div>
            </div>

            <h3 className="text-lg font-bold text-white mb-1">{vehicle.name}</h3>
            <p className="text-gray-400 text-sm font-mono">{vehicle.current_odometer.toLocaleString()} km</p>

            <div className="absolute bottom-0 left-0 w-full h-1 bg-gradient-to-r from-primary to-secondary opacity-0 group-hover:opacity-100 transition-opacity rounded-b-xl" />
        </Link>
    );
}
