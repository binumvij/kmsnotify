import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getVehicles, createVehicle } from '../api/endpoints';
import VehicleCard from '../components/vehicle/VehicleCard';
import { Plus, X } from 'lucide-react';
import { useState } from 'react';

export default function Dashboard() {
    const [isModalOpen, setIsModalOpen] = useState(false);
    const queryClient = useQueryClient();

    const { data: vehicles, isLoading } = useQuery({
        queryKey: ['vehicles'],
        queryFn: getVehicles,
    });

    const createMutation = useMutation({
        mutationFn: createVehicle,
        onSuccess: () => {
            queryClient.invalidateQueries(['vehicles']);
            setIsModalOpen(false);
        },
    });

    const handleAddVehicle = (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        createMutation.mutate({
            name: formData.get('name'),
            vehicle_type: formData.get('type'),
            current_odometer: parseInt(formData.get('odometer')),
        });
    };

    if (isLoading) return <div className="text-center py-20">Loading Garage...</div>;

    return (
        <div>
            <div className="flex justify-between items-center mb-8">
                <h1 className="text-3xl font-bold">My Garage</h1>
                <button
                    onClick={() => setIsModalOpen(true)}
                    className="flex items-center gap-2 bg-primary hover:bg-primary/90 text-white px-4 py-2 rounded-lg font-medium transition-colors"
                >
                    <Plus className="h-5 w-5" />
                    Add Vehicle
                </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {vehicles?.map((vehicle) => (
                    <VehicleCard key={vehicle.id} vehicle={vehicle} />
                ))}
            </div>

            {/* Add Vehicle Modal */}
            {isModalOpen && (
                <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
                    <div className="bg-surface rounded-2xl w-full max-w-md p-6 border border-white/10">
                        <div className="flex justify-between items-center mb-6">
                            <h2 className="text-xl font-bold">Add New Vehicle</h2>
                            <button onClick={() => setIsModalOpen(false)} className="text-gray-400 hover:text-white">
                                <X className="h-6 w-6" />
                            </button>
                        </div>

                        <form onSubmit={handleAddVehicle} className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-400 mb-1">Vehicle Name</label>
                                <input name="name" required className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none" placeholder="e.g. Daily Driver" />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-400 mb-1">Type</label>
                                <select name="type" className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none">
                                    <option value="BIKE">Bike</option>
                                    <option value="CAR">Car</option>
                                </select>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-400 mb-1">Current Odometer (km)</label>
                                <input name="odometer" type="number" required className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none" placeholder="0" />
                            </div>

                            <button
                                type="submit"
                                disabled={createMutation.isPending}
                                className="w-full bg-primary hover:bg-primary/90 text-white py-3 rounded-lg font-bold mt-4 transition-colors"
                            >
                                {createMutation.isPending ? 'Adding...' : 'Add to Garage'}
                            </button>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
