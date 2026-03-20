import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Users, Trash2, Eye, Search, RefreshCw, UserCheck, UserX, Shield } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { useToast } from '@/hooks/use-toast';
import api from '../../services/api';

const itemVar = { hidden: { y: 16, opacity: 0 }, show: { y: 0, opacity: 1, transition: { type: 'spring', stiffness: 320, damping: 26 } } };
const containerVar = { hidden: { opacity: 0 }, show: { opacity: 1, transition: { staggerChildren: 0.07 } } };

const ROLE_STYLE = {
  Admin:  { bg: 'bg-purple-500/15 text-purple-400 border-purple-500/30',   icon: <Shield className="w-3 h-3" /> },
  Editor: { bg: 'bg-blue-500/15 text-blue-400 border-blue-500/30',         icon: <UserCheck className="w-3 h-3" /> },
  Viewer: { bg: 'bg-slate-500/15 text-slate-400 border-slate-500/30',      icon: null },
};

export default function UsersPage() {
  const [users, setUsers] = useState([]);
  const [filtered, setFiltered] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [viewUser, setViewUser] = useState(null);
  const { toast } = useToast();

  const fetchUsers = async () => {
    setLoading(true);
    try {
      const res = await api.get('/users');
      setUsers(res.data);
      setFiltered(res.data);
    } catch {
      toast({ variant: 'destructive', title: 'Error', description: 'Could not load users.' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchUsers(); }, []);

  useEffect(() => {
    const q = search.toLowerCase();
    setFiltered(users.filter(u =>
      u.name.toLowerCase().includes(q) ||
      u.email.toLowerCase().includes(q) ||
      u.role.toLowerCase().includes(q)
    ));
  }, [search, users]);

  const deleteUser = (id) => {
    setUsers(prev => prev.filter(u => u.id !== id));
    toast({ title: '🗑️ User removed', description: 'User has been deleted from the list.' });
  };

  const stats = [
    { label: 'Total Users',    value: users.length,                                          color: 'text-blue-400' },
    { label: 'Active',         value: users.filter(u => u.status === 'Active').length,        color: 'text-green-400' },
    { label: 'Inactive',       value: users.filter(u => u.status === 'Inactive').length,      color: 'text-red-400' },
    { label: 'Admins',         value: users.filter(u => u.role === 'Admin').length,           color: 'text-purple-400' },
  ];

  return (
    <motion.div className="space-y-6" variants={containerVar} initial="hidden" animate="show">
      {/* Header */}
      <motion.div variants={itemVar} className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">User Management</h2>
          <p className="text-muted-foreground mt-1">View, search and manage all registered users.</p>
        </div>
        <motion.div whileHover={{ scale: 1.04 }} whileTap={{ scale: 0.96 }}>
          <Button onClick={fetchUsers} variant="outline" size="sm" className="flex items-center gap-2">
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
          </Button>
        </motion.div>
      </motion.div>

      {/* Stat mini cards */}
      <motion.div variants={itemVar} className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {stats.map(({ label, value, color }) => (
          <div key={label} className="glass-card rounded-xl p-4 border border-border/50 text-center">
            <p className={`text-2xl font-extrabold ${color}`}>{value}</p>
            <p className="text-xs text-muted-foreground mt-0.5 font-medium">{label}</p>
          </div>
        ))}
      </motion.div>

      {/* Table card */}
      <motion.div variants={itemVar} className="glass-card rounded-2xl border border-border/50 overflow-hidden">
        {/* Toolbar */}
        <div className="flex items-center gap-3 p-4 border-b border-border/50">
          <div className="relative flex-1 max-w-xs">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              placeholder="Search by name, email, role…"
              value={search}
              onChange={e => setSearch(e.target.value)}
              className="pl-9 h-9 text-sm"
            />
          </div>
          <span className="text-xs text-muted-foreground ml-auto">{filtered.length} users</span>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border/50 bg-muted/10">
                {['Name', 'Email', 'Role', 'Status', 'Actions'].map(h => (
                  <th key={h} className="text-left px-5 py-3 text-xs font-bold text-muted-foreground uppercase tracking-wider">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              <AnimatePresence>
                {loading ? (
                  Array.from({ length: 4 }).map((_, i) => (
                    <tr key={i} className="border-b border-border/30">
                      {Array.from({ length: 5 }).map((_, j) => (
                        <td key={j} className="px-5 py-4">
                          <div className="h-3 bg-muted/40 rounded-full animate-pulse" style={{ width: `${60 + j * 10}%` }} />
                        </td>
                      ))}
                    </tr>
                  ))
                ) : filtered.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="text-center py-12 text-muted-foreground italic">
                      No users found {search && `matching "${search}"`}
                    </td>
                  </tr>
                ) : filtered.map((u, i) => {
                  const roleStyle = ROLE_STYLE[u.role] || ROLE_STYLE.Viewer;
                  const isActive = u.status === 'Active';
                  return (
                    <motion.tr
                      key={u.id}
                      initial={{ opacity: 0, x: -8 }}
                      animate={{ opacity: 1, x: 0 }}
                      exit={{ opacity: 0, x: 8 }}
                      transition={{ delay: i * 0.05 }}
                      className="border-b border-border/30 hover:bg-muted/10 transition-colors group"
                    >
                      {/* Name */}
                      <td className="px-5 py-3.5">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded-full bg-primary/15 border border-primary/25 flex items-center justify-center text-xs font-bold text-primary">
                            {u.name.charAt(0)}
                          </div>
                          <span className="font-medium">{u.name}</span>
                        </div>
                      </td>
                      {/* Email */}
                      <td className="px-5 py-3.5 text-muted-foreground font-mono text-xs">{u.email}</td>
                      {/* Role */}
                      <td className="px-5 py-3.5">
                        <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-bold border ${roleStyle.bg}`}>
                          {roleStyle.icon}{u.role}
                        </span>
                      </td>
                      {/* Status */}
                      <td className="px-5 py-3.5">
                        <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold border ${
                          isActive ? 'bg-green-500/15 text-green-400 border-green-500/30' : 'bg-red-500/15 text-red-400 border-red-500/30'
                        }`}>
                          <span className={`w-1.5 h-1.5 rounded-full ${isActive ? 'bg-green-400' : 'bg-red-400'}`} />
                          {u.status}
                        </span>
                      </td>
                      {/* Actions */}
                      <td className="px-5 py-3.5">
                        <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                          <motion.button
                            whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.9 }}
                            onClick={() => setViewUser(u)}
                            className="p-1.5 rounded-lg bg-primary/10 text-primary border border-primary/25 hover:bg-primary/20 transition-colors"
                            title="View user">
                            <Eye className="w-3.5 h-3.5" />
                          </motion.button>
                          <motion.button
                            whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.9 }}
                            onClick={() => deleteUser(u.id)}
                            className="p-1.5 rounded-lg bg-red-500/10 text-red-400 border border-red-500/25 hover:bg-red-500/20 transition-colors"
                            title="Delete user">
                            <Trash2 className="w-3.5 h-3.5" />
                          </motion.button>
                        </div>
                      </td>
                    </motion.tr>
                  );
                })}
              </AnimatePresence>
            </tbody>
          </table>
        </div>
      </motion.div>

      {/* View User Modal */}
      <AnimatePresence>
        {viewUser && (
          <motion.div
            className="fixed inset-0 z-50 flex items-center justify-center p-4"
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onClick={() => setViewUser(null)}
          >
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" />
            <motion.div
              className="relative z-10 glass-card rounded-2xl border border-border/60 p-6 w-full max-w-sm shadow-2xl"
              initial={{ scale: 0.9, y: 20 }} animate={{ scale: 1, y: 0 }} exit={{ scale: 0.9, y: 20 }}
              onClick={e => e.stopPropagation()}
            >
              <div className="flex items-center gap-4 mb-4">
                <div className="w-14 h-14 rounded-full bg-primary/15 border-2 border-primary/30 flex items-center justify-center text-2xl font-extrabold text-primary">
                  {viewUser.name.charAt(0)}
                </div>
                <div>
                  <h3 className="text-lg font-bold">{viewUser.name}</h3>
                  <p className="text-xs text-muted-foreground">{viewUser.email}</p>
                </div>
              </div>
              <div className="space-y-2 text-sm">
                {[['Role', viewUser.role], ['Status', viewUser.status], ['ID', `#${viewUser.id}`]].map(([k, v]) => (
                  <div key={k} className="flex justify-between py-2 border-b border-border/30">
                    <span className="text-muted-foreground">{k}</span>
                    <span className="font-semibold">{v}</span>
                  </div>
                ))}
              </div>
              <Button onClick={() => setViewUser(null)} className="w-full mt-5" variant="outline">Close</Button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
