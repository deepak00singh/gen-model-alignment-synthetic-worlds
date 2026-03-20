import { useState, useEffect } from 'react';
import { NavLink } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { LayoutDashboard, Users, Settings, Database, LogOut, ChevronLeft, ChevronRight, X } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';

const navItems = [
  { name: 'Dashboard',    icon: LayoutDashboard, path: '/dashboard' },
  { name: 'Data Manager', icon: Database,         path: '/data'      },
  { name: 'Users',        icon: Users,            path: '/users'     },
  { name: 'Settings',     icon: Settings,         path: '/settings'  },
];

export default function Sidebar({ isOpen, setIsOpen }) {
  const { logout } = useAuth();
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);

  // Detect mobile breakpoint
  useEffect(() => {
    const handler = () => {
      const mobile = window.innerWidth < 768;
      setIsMobile(mobile);
      // Auto-collapse on small screens
      if (mobile) setIsOpen(false);
    };
    window.addEventListener('resize', handler);
    return () => window.removeEventListener('resize', handler);
  }, [setIsOpen]);

  // Close sidebar when navigating on mobile
  const handleNavClick = () => {
    if (isMobile) setIsOpen(false);
  };

  return (
    <>
      {/* Mobile overlay */}
      <AnimatePresence>
        {isMobile && isOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-30 md:hidden"
            onClick={() => setIsOpen(false)}
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <motion.div
        initial={false}
        animate={{ width: isOpen ? 260 : isMobile ? 0 : 80 }}
        className={cn(
          "h-screen bg-card border-r border-border flex flex-col pt-6 pb-4 relative overflow-hidden shrink-0",
          isMobile && "fixed left-0 top-0 z-40 shadow-2xl"
        )}
      >
        {/* Logo */}
        <div className="flex items-center justify-center mb-8 px-4 h-12 relative">
          <AnimatePresence mode="wait">
            {isOpen ? (
              <motion.div
                key="logo-text"
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -8 }}
                className="font-bold text-2xl bg-clip-text text-transparent bg-gradient-to-r from-primary to-blue-500 whitespace-nowrap"
              >
                SaaSFlow
              </motion.div>
            ) : !isMobile ? (
              <motion.div
                key="logo-icon"
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.8 }}
                className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center text-primary-foreground font-bold"
              >
                S
              </motion.div>
            ) : null}
          </AnimatePresence>

          {/* Mobile close button */}
          {isMobile && isOpen && (
            <button
              onClick={() => setIsOpen(false)}
              className="absolute right-3 top-0 p-1 rounded-lg text-muted-foreground hover:text-foreground hover:bg-muted/50 transition-colors"
            >
              <X size={18} />
            </button>
          )}
        </div>

        {/* Desktop collapse toggle */}
        {!isMobile && (
          <button
            onClick={() => setIsOpen(!isOpen)}
            className="absolute -right-3 top-8 w-6 h-6 rounded-full bg-primary text-primary-foreground flex items-center justify-center shadow-md cursor-pointer hover:scale-110 transition-transform z-10"
          >
            {isOpen ? <ChevronLeft size={14} /> : <ChevronRight size={14} />}
          </button>
        )}

        {/* Nav links */}
        <nav className="flex-1 px-3 space-y-1 overflow-y-auto">
          {navItems.map((item) => (
            <NavLink
              key={item.name}
              to={item.path}
              onClick={handleNavClick}
              className={({ isActive }) =>
                cn(
                  "flex items-center px-3 py-2.5 rounded-lg transition-all duration-150 group relative overflow-hidden",
                  isActive
                    ? "bg-primary/10 text-primary font-medium"
                    : "text-muted-foreground hover:bg-muted/50 hover:text-foreground"
                )
              }
            >
              {({ isActive }) => (
                <>
                  {isActive && (
                    <motion.div
                      layoutId="activeTab"
                      className="absolute left-0 top-0 bottom-0 w-1 bg-primary rounded-r-full"
                      initial={false}
                      transition={{ type: "spring", stiffness: 300, damping: 30 }}
                    />
                  )}
                  <item.icon className="w-5 h-5 min-w-[20px] shrink-0" />
                  <motion.span
                    initial={false}
                    animate={{
                      opacity: isOpen ? 1 : 0,
                      width: isOpen ? "auto" : 0,
                      marginLeft: isOpen ? 12 : 0
                    }}
                    className="whitespace-nowrap overflow-hidden text-sm"
                  >
                    {item.name}
                  </motion.span>
                  {/* Tooltip on collapsed desktop */}
                  {!isOpen && !isMobile && (
                    <div className="absolute left-full ml-2 px-2 py-1 bg-popover border border-border rounded-md text-xs font-medium text-foreground opacity-0 group-hover:opacity-100 pointer-events-none transition-opacity whitespace-nowrap z-50 shadow-lg">
                      {item.name}
                    </div>
                  )}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        {/* Logout */}
        <div className="px-3 mt-2">
          <Button
            variant="ghost"
            className={cn(
              "w-full justify-start text-muted-foreground hover:text-destructive hover:bg-destructive/10 transition-colors",
              !isOpen && !isMobile && "justify-center px-0"
            )}
            onClick={logout}
          >
            <LogOut className="w-5 h-5 min-w-[20px] shrink-0" />
            <motion.span
              initial={false}
              animate={{
                opacity: isOpen ? 1 : 0,
                width: isOpen ? "auto" : 0,
                marginLeft: isOpen ? 12 : 0
              }}
              className="whitespace-nowrap overflow-hidden text-sm"
            >
              Logout
            </motion.span>
          </Button>
        </div>
      </motion.div>
    </>
  );
}
