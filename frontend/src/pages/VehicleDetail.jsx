import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getVehicle, getReminders, addReading, createReminder, getNotes, createNote, updateNote, deleteNote } from '../api/endpoints';
import { ArrowLeft, Plus, Gauge, AlertCircle, Check, X, StickyNote, Edit2, Trash2 } from 'lucide-react';
import { useState } from 'react';

export default function VehicleDetail() {
    const { id } = useParams();
    const navigate = useNavigate();
    const queryClient = useQueryClient();
    const [isLogModalOpen, setIsLogModalOpen] = useState(false);
    const [isReminderModalOpen, setIsReminderModalOpen] = useState(false);
    const [isNoteModalOpen, setIsNoteModalOpen] = useState(false);
    const [editingNote, setEditingNote] = useState(null);

    const { data: vehicle, isLoading: isVehicleLoading } = useQuery({
        queryKey: ['vehicle', id],
        queryFn: () => getVehicle(id),
    });

    const { data: reminders, isLoading: isRemindersLoading } = useQuery({
        queryKey: ['reminders', id],
        queryFn: () => getReminders(id),
    });

    const { data: notes, isLoading: isNotesLoading } = useQuery({
        queryKey: ['notes', id],
        queryFn: () => getNotes(id),
    });

    const logMutation = useMutation({
        mutationFn: (reading) => addReading(id, reading),
        onSuccess: () => {
            queryClient.invalidateQueries(['vehicle', id]);
            queryClient.invalidateQueries(['reminders', id]);
            setIsLogModalOpen(false);
        },
    });

    const reminderMutation = useMutation({
        mutationFn: (data) => createReminder(id, data),
        onSuccess: () => {
            queryClient.invalidateQueries(['reminders', id]);
            setIsReminderModalOpen(false);
        },
    });

    const noteMutation = useMutation({
        mutationFn: (data) => editingNote
            ? updateNote(id, editingNote.id, data)
            : createNote(id, data),
        onSuccess: () => {
            queryClient.invalidateQueries(['notes', id]);
            setIsNoteModalOpen(false);
            setEditingNote(null);
        },
    });

    const deleteNoteMutation = useMutation({
        mutationFn: (noteId) => deleteNote(id, noteId),
        onSuccess: () => {
            queryClient.invalidateQueries(['notes', id]);
        },
    });

    const handleEditNote = (note) => {
        setEditingNote(note);
        setIsNoteModalOpen(true);
    };

    const handleAddNote = () => {
        setEditingNote(null);
        setIsNoteModalOpen(true);
    };

    if (isVehicleLoading || isRemindersLoading || isNotesLoading) return <div className="text-center py-20">Loading Cockpit...</div>;

    return (
        <div>
            <button onClick={() => navigate('/dashboard')} className="flex items-center text-gray-400 hover:text-white mb-6 transition-colors">
                <ArrowLeft className="h-5 w-5 mr-2" /> Back to Garage
            </button>

            {/* Header / Odometer */}
            <div className="bg-surface rounded-2xl p-8 mb-8 border border-white/5 relative overflow-hidden">
                <div className="relative z-10 flex flex-col md:flex-row justify-between items-center gap-6">
                    <div>
                        <h1 className="text-4xl font-bold mb-2">{vehicle.name}</h1>
                        <div className="flex items-center gap-2 text-gray-400">
                            <span className="px-3 py-1 bg-white/5 rounded-full text-sm">{vehicle.vehicle_type}</span>
                            <span>Owner: {vehicle.owner.username}</span>
                        </div>
                    </div>

                    <div className="text-center md:text-right">
                        <div className="text-sm text-gray-400 uppercase tracking-wider mb-1">Current Odometer</div>
                        <div className="text-5xl font-mono font-bold text-primary tracking-tight">
                            {vehicle.current_odometer.toLocaleString()} <span className="text-2xl text-gray-500">km</span>
                        </div>
                        <button
                            onClick={() => setIsLogModalOpen(true)}
                            className="mt-4 bg-white/10 hover:bg-white/20 text-white px-6 py-2 rounded-full text-sm font-medium transition-colors"
                        >
                            Update Reading
                        </button>
                    </div>
                </div>
                <div className="absolute top-0 right-0 -mt-10 -mr-10 w-64 h-64 bg-primary/5 rounded-full blur-3xl" />
            </div>

            {/* Reminders Section */}
            <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-bold flex items-center gap-2">
                    <AlertCircle className="h-6 w-6 text-secondary" />
                    Maintenance Schedule
                </h2>
                <button
                    onClick={() => setIsReminderModalOpen(true)}
                    className="flex items-center gap-2 bg-surface hover:bg-surface/80 border border-white/10 px-4 py-2 rounded-lg text-sm transition-colors"
                >
                    <Plus className="h-4 w-4" /> Add Reminder
                </button>
            </div>

            <div className="grid gap-4 mb-12">
                {reminders?.map((reminder) => {
                    const totalInterval = reminder.interval_km;
                    const kmSinceLast = vehicle.current_odometer - reminder.last_performed_km;
                    const percentage = Math.min(100, Math.max(0, (kmSinceLast / totalInterval) * 100));
                    const isDue = reminder.is_due;

                    return (
                        <div key={reminder.id} className="bg-surface rounded-xl p-6 border border-white/5">
                            <div className="flex justify-between items-start mb-4">
                                <div>
                                    <h3 className="text-xl font-bold">{reminder.name}</h3>
                                    <p className="text-gray-400 text-sm">Every {reminder.interval_km.toLocaleString()} km</p>
                                </div>
                                {isDue ? (
                                    <span className="px-3 py-1 bg-danger/20 text-danger rounded-full text-sm font-bold animate-pulse">DUE NOW</span>
                                ) : (reminder.next_due_km - vehicle.current_odometer <= 500) ? (
                                    <span className="px-3 py-1 bg-orange-500/20 text-orange-500 rounded-full text-sm font-bold">DUE SOON</span>
                                ) : (
                                    <span className="px-3 py-1 bg-primary/20 text-primary rounded-full text-sm font-medium">
                                        {reminder.next_due_km - vehicle.current_odometer} km remaining
                                    </span>
                                )}
                            </div>

                            {/* Progress Bar */}
                            <div className="relative h-4 bg-background rounded-full overflow-hidden mb-2">
                                <div
                                    className={`absolute top-0 left-0 h-full transition-all duration-1000 ${isDue ? 'bg-danger' :
                                        (reminder.next_due_km - vehicle.current_odometer <= 500) ? 'bg-orange-500' : 'bg-primary'
                                        }`}
                                    style={{ width: `${percentage}%` }}
                                />
                            </div>
                            <div className="flex justify-between text-xs text-gray-500 font-mono">
                                <span>Last: {reminder.last_performed_km} km</span>
                                <span>Due: {reminder.next_due_km} km</span>
                            </div>
                        </div>
                    );
                })}
                {reminders?.length === 0 && (
                    <div className="text-center py-12 text-gray-500 bg-surface/30 rounded-xl border border-dashed border-white/10">
                        No reminders set. Add one to get started!
                    </div>
                )}
            </div>

            {/* Notes Section - Separate from Reminders */}
            <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-bold flex items-center gap-2">
                    <StickyNote className="h-6 w-6 text-yellow-500" />
                    Mechanic Notes & Reminders
                </h2>
                <button
                    onClick={handleAddNote}
                    className="flex items-center gap-2 bg-surface hover:bg-surface/80 border border-white/10 px-4 py-2 rounded-lg text-sm transition-colors"
                >
                    <Plus className="h-4 w-4" /> Add Note
                </button>
            </div>

            <div className="grid md:grid-cols-2 gap-4">
                {notes?.map((note) => (
                    <div key={note.id} className="bg-surface rounded-xl p-5 border border-white/5 hover:border-white/10 transition-all">
                        <div className="flex justify-between items-start mb-3">
                            <h3 className="text-lg font-semibold text-white">{note.title}</h3>
                            <div className="flex gap-2">
                                <button
                                    onClick={() => handleEditNote(note)}
                                    className="text-primary hover:text-primary/80 transition-colors"
                                >
                                    <Edit2 className="h-4 w-4" />
                                </button>
                                <button
                                    onClick={() => {
                                        if (window.confirm('Are you sure you want to delete this note?')) {
                                            deleteNoteMutation.mutate(note.id);
                                        }
                                    }}
                                    className="text-danger hover:text-danger/80 transition-colors"
                                >
                                    <Trash2 className="h-4 w-4" />
                                </button>
                            </div>
                        </div>
                        <p className="text-gray-300 text-sm whitespace-pre-wrap">{note.content}</p>
                        <div className="mt-3 text-xs text-gray-500">
                            Updated: {new Date(note.updated_at).toLocaleDateString()}
                        </div>
                    </div>
                ))}
                {notes?.length === 0 && (
                    <div className="col-span-2 text-center py-12 text-gray-500 bg-surface/30 rounded-xl border border-dashed border-white/10">
                        No notes yet. Add notes or reminders for your mechanic!
                    </div>
                )}
            </div>

            {/* Log Modal */}
            {isLogModalOpen && (
                <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
                    <div className="bg-surface rounded-2xl w-full max-w-md p-6 border border-white/10">
                        <div className="flex justify-between items-center mb-6">
                            <h2 className="text-xl font-bold">Log Trip</h2>
                            <button onClick={() => setIsLogModalOpen(false)}><X className="h-6 w-6 text-gray-400" /></button>
                        </div>
                        <form onSubmit={(e) => {
                            e.preventDefault();
                            logMutation.mutate(parseInt(new FormData(e.target).get('reading')));
                        }}>
                            <label className="block text-sm font-medium text-gray-400 mb-1">New Odometer Reading</label>
                            <input
                                name="reading"
                                type="number"
                                defaultValue={vehicle.current_odometer}
                                min={vehicle.current_odometer}
                                required
                                className="w-full bg-background border border-white/10 rounded-lg p-3 text-white text-2xl font-mono focus:border-primary focus:outline-none mb-4"
                            />
                            <button type="submit" className="w-full bg-primary hover:bg-primary/90 text-white py-3 rounded-lg font-bold">Update</button>
                        </form>
                    </div>
                </div>
            )}

            {/* Reminder Modal */}
            {isReminderModalOpen && (
                <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
                    <div className="bg-surface rounded-2xl w-full max-w-md p-6 border border-white/10">
                        <div className="flex justify-between items-center mb-6">
                            <h2 className="text-xl font-bold">Add Maintenance Reminder</h2>
                            <button onClick={() => setIsReminderModalOpen(false)}><X className="h-6 w-6 text-gray-400" /></button>
                        </div>
                        <form onSubmit={(e) => {
                            e.preventDefault();
                            const fd = new FormData(e.target);
                            const lastPerformedInput = fd.get('last_performed');
                            const lastPerformed = lastPerformedInput === '' ? vehicle.current_odometer : parseInt(lastPerformedInput);

                            reminderMutation.mutate({
                                name: fd.get('name'),
                                interval_km: parseInt(fd.get('interval')),
                                last_performed_km: lastPerformed,
                            });
                        }}>
                            <div className="space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-gray-400 mb-1">Task Name</label>
                                    <input name="name" required placeholder="e.g. Oil Change" className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none" />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium text-gray-400 mb-1">Interval (km)</label>
                                    <input name="interval" type="number" required placeholder="3000" className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none" />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium text-gray-400 mb-1">Last Performed At (km)</label>
                                    <input name="last_performed" type="number" defaultValue={vehicle.current_odometer} className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none" />
                                    <p className="text-xs text-gray-500 mt-1">Defaults to current odometer if empty.</p>
                                </div>
                                <button type="submit" className="w-full bg-primary hover:bg-primary/90 text-white py-3 rounded-lg font-bold mt-2">Set Reminder</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Note Modal */}
            {isNoteModalOpen && (
                <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
                    <div className="bg-surface rounded-2xl w-full max-w-md p-6 border border-white/10">
                        <div className="flex justify-between items-center mb-6">
                            <h2 className="text-xl font-bold">{editingNote ? 'Edit Note' : 'Add Note'}</h2>
                            <button onClick={() => { setIsNoteModalOpen(false); setEditingNote(null); }}>
                                <X className="h-6 w-6 text-gray-400" />
                            </button>
                        </div>
                        <form onSubmit={(e) => {
                            e.preventDefault();
                            const fd = new FormData(e.target);
                            noteMutation.mutate({
                                title: fd.get('title'),
                                content: fd.get('content'),
                            });
                        }}>
                            <div className="space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-gray-400 mb-1">Title</label>
                                    <input
                                        name="title"
                                        required
                                        defaultValue={editingNote?.title}
                                        placeholder="e.g. Check brake fluid level"
                                        className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium text-gray-400 mb-1">Content</label>
                                    <textarea
                                        name="content"
                                        required
                                        defaultValue={editingNote?.content}
                                        rows="5"
                                        placeholder="Reminder: Ask mechanic to check brake pads, inspect for wear..."
                                        className="w-full bg-background border border-white/10 rounded-lg p-3 text-white focus:border-primary focus:outline-none resize-none"
                                    />
                                </div>
                                <button type="submit" className="w-full bg-primary hover:bg-primary/90 text-white py-3 rounded-lg font-bold">
                                    {editingNote ? 'Update Note' : 'Add Note'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
