import { useState } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../../context/AuthContext';
import { useTheme } from '../../context/ThemeContext';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../../components/ui/card';
import { useToast } from '@/hooks/use-toast';
import { User, Lock, Bell, Palette, Shield, Save, Eye, EyeOff } from 'lucide-react';

const itemVar  = { hidden: { y: 14, opacity: 0 }, show: { y: 0, opacity: 1, transition: { type: 'spring', stiffness: 320, damping: 26 } } };
const contVar  = { hidden: { opacity: 0 }, show: { opacity: 1, transition: { staggerChildren: 0.08 } } };

function Toggle({ on, onChange }) {
  return (
    <motion.button onClick={() => onChange(!on)} whileTap={{ scale: 0.94 }}
      className={`relative w-11 h-6 rounded-full transition-colors duration-300 ${on ? 'bg-primary' : 'bg-muted border border-border'}`}>
      <motion.div className="absolute top-0.5 w-5 h-5 rounded-full bg-white shadow"
        animate={{ left: on ? '23px' : '2px' }} transition={{ type: 'spring', stiffness: 500, damping: 35 }} />
    </motion.button>
  );
}

// ── localStorage helpers ──────────────────────────────────────────────────
const LS_PROFILE = 'saas_settings_profile';
const LS_NOTIFS  = 'saas_settings_notifs';

const loadProfile = (user) => {
  try {
    const saved = JSON.parse(localStorage.getItem(LS_PROFILE));
    return saved || { name: user?.name || '', email: user?.email || '' };
  } catch { return { name: user?.name || '', email: user?.email || '' }; }
};

const loadNotifs = () => {
  try {
    const saved = JSON.parse(localStorage.getItem(LS_NOTIFS));
    return saved || { email: true, marketing: false, evaluations: true };
  } catch { return { email: true, marketing: false, evaluations: true }; }
};

export default function Settings() {
  const { user } = useAuth();
  const { theme, setTheme } = useTheme();
  const { toast } = useToast();

  const [profile, setProfile] = useState(() => loadProfile(user));
  const [passwords, setPasswords] = useState({ current: '', newPwd: '', confirm: '' });
  const [showPwd, setShowPwd] = useState(false);
  const [notifs, setNotifs] = useState(() => loadNotifs());
  const [saving, setSaving] = useState(false);

  // Auto-save notifications whenever they change
  const updateNotif = (key, val) => {
    setNotifs(prev => {
      const next = { ...prev, [key]: val };
      localStorage.setItem(LS_NOTIFS, JSON.stringify(next));
      return next;
    });
  };

  const handleSaveProfile = async () => {
    setSaving(true);
    await new Promise(r => setTimeout(r, 800));
    // Persist to localStorage
    localStorage.setItem(LS_PROFILE, JSON.stringify(profile));
    setSaving(false);
    toast({ title: '✅ Profile saved', description: 'Your details will persist after refresh.' });
  };

  const handleChangePassword = async () => {
    if (!passwords.current) return toast({ variant: 'destructive', title: 'Error', description: 'Enter your current password.' });
    if (passwords.newPwd.length < 6) return toast({ variant: 'destructive', title: 'Error', description: 'New password must be at least 6 characters.' });
    if (passwords.newPwd !== passwords.confirm) return toast({ variant: 'destructive', title: 'Error', description: 'Passwords do not match.' });
    setSaving(true);
    await new Promise(r => setTimeout(r, 800));
    setSaving(false);
    setPasswords({ current: '', newPwd: '', confirm: '' });
    toast({ title: '🔐 Password changed', description: 'Your password has been updated successfully.' });
  };

  return (
    <motion.div className="space-y-6 max-w-3xl" variants={contVar} initial="hidden" animate="show">
      <motion.div variants={itemVar}>
        <h2 className="text-3xl font-bold tracking-tight">Settings</h2>
        <p className="text-muted-foreground mt-1">Manage your account, security and preferences.</p>
      </motion.div>

      {/* ── Account Settings ──────────────────────────────────────────── */}
      <motion.div variants={itemVar}>
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <User className="w-5 h-5 text-primary" />
              <CardTitle>Account Settings</CardTitle>
            </div>
            <CardDescription>Update your name and email address.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4 mb-2">
              <div className="w-16 h-16 rounded-full bg-primary/15 border-2 border-primary/30 flex items-center justify-center text-2xl font-extrabold text-primary">
                {(profile.name || 'U').charAt(0).toUpperCase()}
              </div>
              <div>
                <p className="font-semibold">{profile.name || 'Your Name'}</p>
                <p className="text-sm text-muted-foreground">{profile.email || 'email@example.com'}</p>
              </div>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <Label htmlFor="name">Username / Display Name</Label>
                <Input id="name" value={profile.name} onChange={e => setProfile(p => ({ ...p, name: e.target.value }))} placeholder="Deepak Singh" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="email">Email Address</Label>
                <Input id="email" type="email" value={profile.email} onChange={e => setProfile(p => ({ ...p, email: e.target.value }))} placeholder="you@example.com" />
              </div>
            </div>
            <Button onClick={handleSaveProfile} disabled={saving} className="flex items-center gap-2">
              <Save className="w-4 h-4" />{saving ? 'Saving…' : 'Update Profile'}
            </Button>
          </CardContent>
        </Card>
      </motion.div>

      {/* ── Change Password ───────────────────────────────────────────── */}
      <motion.div variants={itemVar}>
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Lock className="w-5 h-5 text-primary" />
              <CardTitle>Change Password</CardTitle>
            </div>
            <CardDescription>Use a strong password with at least 6 characters.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="cur-pwd">Current Password</Label>
              <div className="relative">
                <Input id="cur-pwd" type={showPwd ? 'text' : 'password'} value={passwords.current}
                  onChange={e => setPasswords(p => ({ ...p, current: e.target.value }))} placeholder="••••••••" />
                <button onClick={() => setShowPwd(s => !s)} className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground">
                  {showPwd ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <Label htmlFor="new-pwd">New Password</Label>
                <Input id="new-pwd" type={showPwd ? 'text' : 'password'} value={passwords.newPwd}
                  onChange={e => setPasswords(p => ({ ...p, newPwd: e.target.value }))} placeholder="Min. 6 characters" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="confirm-pwd">Confirm New Password</Label>
                <Input id="confirm-pwd" type={showPwd ? 'text' : 'password'} value={passwords.confirm}
                  onChange={e => setPasswords(p => ({ ...p, confirm: e.target.value }))} placeholder="Repeat password" />
              </div>
            </div>
            {passwords.newPwd && (
              <div className="flex items-center gap-2">
                <div className="flex-1 h-1.5 rounded-full bg-muted overflow-hidden">
                  <motion.div className="h-full rounded-full"
                    style={{ background: passwords.newPwd.length < 6 ? '#ef4444' : passwords.newPwd.length < 10 ? '#f59e0b' : '#22c55e' }}
                    animate={{ width: `${Math.min(passwords.newPwd.length * 10, 100)}%` }}
                    transition={{ duration: 0.3 }} />
                </div>
                <span className="text-[11px] text-muted-foreground">
                  {passwords.newPwd.length < 6 ? 'Too short' : passwords.newPwd.length < 10 ? 'Medium' : 'Strong'}
                </span>
              </div>
            )}
            <Button onClick={handleChangePassword} disabled={saving} variant="outline" className="flex items-center gap-2">
              <Lock className="w-4 h-4" />{saving ? 'Updating…' : 'Change Password'}
            </Button>
          </CardContent>
        </Card>
      </motion.div>

      {/* ── Appearance ───────────────────────────────────────────────── */}
      <motion.div variants={itemVar}>
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Palette className="w-5 h-5 text-primary" />
              <CardTitle>Appearance</CardTitle>
            </div>
            <CardDescription>Choose your preferred theme.</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-3">
              {['light', 'dark', 'system'].map(t => (
                <motion.button key={t} whileHover={{ scale: 1.04 }} whileTap={{ scale: 0.96 }}
                  onClick={() => setTheme(t)}
                  className={`px-5 py-2.5 rounded-xl capitalize font-bold text-sm border transition-all ${
                    theme === t ? 'bg-primary text-primary-foreground border-primary shadow-lg shadow-primary/25' : 'bg-muted/30 text-muted-foreground border-border hover:border-primary/50'
                  }`}>
                  {t === 'light' ? '☀️' : t === 'dark' ? '🌙' : '💻'} {t}
                </motion.button>
              ))}
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* ── Notifications ─────────────────────────────────────────────── */}
      <motion.div variants={itemVar}>
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Bell className="w-5 h-5 text-primary" />
              <CardTitle>Notification Preferences</CardTitle>
            </div>
            <CardDescription>Choose what you get notified about.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {[
              { key: 'email',       label: 'Email Notifications',    desc: 'Account activity and security alerts' },
              { key: 'evaluations', label: 'Evaluation Alerts',      desc: 'Notify when AI predictions complete' },
              { key: 'marketing',   label: 'Marketing Emails',       desc: 'Product updates and news' },
            ].map(({ key, label, desc }) => (
              <div key={key} className="flex items-center justify-between p-4 rounded-xl border border-border/50 bg-muted/10 hover:bg-muted/20 transition-colors">
                <div>
                  <p className="text-sm font-semibold">{label}</p>
                  <p className="text-xs text-muted-foreground mt-0.5">{desc}</p>
                </div>
                <Toggle on={notifs[key]} onChange={v => updateNotif(key, v)} />
              </div>
            ))}
          </CardContent>
        </Card>
      </motion.div>

      {/* ── Danger Zone ───────────────────────────────────────────────── */}
      <motion.div variants={itemVar}>
        <Card className="border-destructive/40">
          <CardHeader>
            <div className="flex items-center gap-2"><Shield className="w-5 h-5 text-destructive" />
              <CardTitle className="text-destructive">Danger Zone</CardTitle>
            </div>
            <CardDescription>These actions are permanent and cannot be undone.</CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="destructive"
              onClick={() => toast({ variant: 'destructive', title: '⚠️ Account Deletion', description: 'This feature is disabled in demo mode.' })}>
              Delete Account
            </Button>
          </CardContent>
        </Card>
      </motion.div>
    </motion.div>
  );
}
