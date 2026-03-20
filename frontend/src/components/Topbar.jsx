import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { Button } from '@/components/ui/button';
import { Moon, Sun, Bell, CheckCheck, Menu } from 'lucide-react';
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { motion, AnimatePresence } from 'framer-motion';
import api from '../services/api';

export default function Topbar({ onMenuClick }) {
  const { user } = useAuth();
  const { theme, setTheme } = useTheme();
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState([]);
  const [unread, setUnread] = useState(0);
  const [loading, setLoading] = useState(false);
  const dropdownRef = useRef(null);

  // Close dropdown on outside click
  useEffect(() => {
    const handler = (e) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
        setNotifOpen(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  // Fetch notifications when dropdown opens
  useEffect(() => {
    if (!notifOpen) return;
    const fetch = async () => {
      setLoading(true);
      try {
        const res = await api.get('/notifications');
        setNotifications(res.data);
        setUnread(0); // mark as read when opened
      } catch {
        setNotifications([{ title: 'Error', message: 'Could not load notifications.', time: '', type: 'error' }]);
      } finally {
        setLoading(false);
      }
    };
    fetch();
  }, [notifOpen]);

  // Poll unread count every 30s
  useEffect(() => {
    const check = async () => {
      try {
        const res = await api.get('/notifications');
        if (!notifOpen) setUnread(res.data.length > 0 ? 1 : 0);
      } catch {}
    };
    check();
    const t = setInterval(check, 30000);
    return () => clearInterval(t);
  }, [notifOpen]);

  const TYPE_COLOR = {
    success: 'bg-green-500/15 border-l-2 border-green-500/60',
    info:    'bg-blue-500/15 border-l-2 border-blue-500/60',
    error:   'bg-red-500/15 border-l-2 border-red-500/60',
  };

  return (
    <header className="h-16 border-b border-border bg-card/50 backdrop-blur-md flex items-center justify-between px-4 md:px-6 sticky top-0 z-10">
      <div className="flex items-center gap-3">
        {/* Hamburger — mobile only */}
        <Button
          variant="ghost" size="icon"
          className="md:hidden text-muted-foreground hover:text-foreground shrink-0"
          onClick={onMenuClick}
        >
          <Menu className="w-5 h-5" />
        </Button>
        <div>
          <h2 className="text-base md:text-lg font-semibold text-foreground leading-tight">
            Welcome back, {user?.name || 'User'}
          </h2>
          <p className="text-xs text-muted-foreground hidden sm:block">
            Here is what's happening today.
          </p>
        </div>
      </div>

      <div className="flex items-center space-x-3">
        {/* Notification Bell */}
        <div className="relative" ref={dropdownRef}>
          <Button
            variant="ghost"
            size="icon"
            className="text-muted-foreground hover:text-foreground relative"
            onClick={() => setNotifOpen(o => !o)}
          >
            <Bell className="w-5 h-5" />
            <AnimatePresence>
              {unread > 0 && (
                <motion.span
                  initial={{ scale: 0 }} animate={{ scale: 1 }} exit={{ scale: 0 }}
                  className="absolute top-2 right-2 w-2 h-2 bg-destructive rounded-full"
                />
              )}
            </AnimatePresence>
          </Button>

          {/* Dropdown */}
          <AnimatePresence>
            {notifOpen && (
              <motion.div
                initial={{ opacity: 0, y: -8, scale: 0.96 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -8, scale: 0.96 }}
                transition={{ duration: 0.18, ease: 'easeOut' }}
                className="absolute right-0 mt-2 w-80 bg-card border border-border rounded-2xl shadow-2xl overflow-hidden z-50"
              >
                {/* Header */}
                <div className="flex items-center justify-between px-4 py-3 border-b border-border/50 bg-muted/10">
                  <span className="text-sm font-bold">Notifications</span>
                  <button
                    onClick={() => { setNotifications([]); setUnread(0); }}
                    className="flex items-center gap-1 text-[10px] text-muted-foreground hover:text-primary transition-colors font-medium"
                  >
                    <CheckCheck className="w-3 h-3" /> Mark all read
                  </button>
                </div>

                {/* List */}
                <div className="max-h-72 overflow-y-auto divide-y divide-border/30">
                  {loading ? (
                    Array.from({ length: 3 }).map((_, i) => (
                      <div key={i} className="px-4 py-3 space-y-1.5">
                        <div className="h-2.5 bg-muted/50 rounded-full w-3/4 animate-pulse" />
                        <div className="h-2 bg-muted/30 rounded-full w-full animate-pulse" />
                      </div>
                    ))
                  ) : notifications.length === 0 ? (
                    <div className="px-4 py-8 text-center text-muted-foreground text-sm italic">
                      🔔 No new notifications
                    </div>
                  ) : (
                    notifications.map((n, i) => (
                      <motion.div
                        key={i}
                        initial={{ opacity: 0, x: 10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: i * 0.06 }}
                        className={`px-4 py-3 hover:bg-muted/20 transition-colors cursor-default ${TYPE_COLOR[n.type] || ''}`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <p className="text-xs font-semibold leading-snug">{n.title}</p>
                          {n.time && <span className="text-[10px] text-muted-foreground shrink-0">{n.time}</span>}
                        </div>
                        <p className="text-[11px] text-muted-foreground mt-0.5 leading-relaxed">{n.message}</p>
                      </motion.div>
                    ))
                  )}
                </div>

                {/* Footer */}
                <div className="px-4 py-2.5 border-t border-border/50 bg-muted/5 text-center">
                  <button className="text-[11px] text-primary hover:underline font-medium">
                    View all activity
                  </button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Theme toggle */}
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
          className="text-muted-foreground hover:text-foreground"
        >
          {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
        </Button>

        <div className="h-8 w-px bg-border mx-1" />

        <div className="flex items-center gap-3">
          <div className="text-right hidden md:block">
            <p className="text-sm font-medium leading-none">{user?.name || 'Guest'}</p>
            <p className="text-xs text-muted-foreground">{user?.email || 'guest@example.com'}</p>
          </div>
          <Avatar className="h-9 w-9 border border-border">
            <AvatarImage src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${user?.name || 'default'}`} />
            <AvatarFallback>{user?.name?.charAt(0) || 'U'}</AvatarFallback>
          </Avatar>
        </div>
      </div>
    </header>
  );
}
