import { Link } from 'react-router-dom';
import { motion, useScroll, useTransform } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { ArrowRight, Activity, Shield, Zap } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Landing() {
  const { user } = useAuth();
  const { scrollYProgress } = useScroll();
  const y1 = useTransform(scrollYProgress, [0, 1], [0, 200]);
  const y2 = useTransform(scrollYProgress, [0, 1], [0, -200]);

  return (
    <div className="min-h-screen bg-background text-foreground overflow-hidden">
      {/* Navbar */}
      <nav className="fixed w-full z-50 top-0 border-b border-white/5 bg-background/50 backdrop-blur-xl">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="font-bold text-2xl tracking-tighter bg-clip-text text-transparent bg-gradient-to-r from-primary to-indigo-500">
            SaaSFlow
          </div>
          <div className="space-x-4">
            {user ? (
              <Button asChild>
                <Link to="/dashboard">Go to Dashboard</Link>
              </Button>
            ) : (
              <>
                <Button variant="ghost" asChild>
                  <Link to="/login">Sign In</Link>
                </Button>
                <Button asChild className="hidden sm:inline-flex shadow-lg shadow-primary/20">
                  <Link to="/register">Get Started</Link>
                </Button>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-32 pb-20 lg:pt-48 lg:pb-32 overflow-hidden px-6">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-primary/20 via-background to-background" />
        
        {/* Parallax elements */}
        <motion.div style={{ y: y1 }} className="absolute top-1/4 left-1/4 w-72 h-72 bg-primary/30 rounded-full blur-[100px] -z-10 mix-blend-screen" />
        <motion.div style={{ y: y2 }} className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-indigo-500/20 rounded-full blur-[100px] -z-10 mix-blend-screen" />

        <div className="max-w-4xl mx-auto text-center relative z-10">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
            <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-8 bg-clip-text text-transparent bg-gradient-to-b from-foreground to-foreground/60">
              The Engine for <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary to-indigo-500">
                Synthetic Generation
              </span>
            </h1>
            <p className="text-xl text-muted-foreground mb-10 max-w-2xl mx-auto leading-relaxed">
              Build, test, and analyze language models with zero-shot logic generalization directly from your premium dashboard. Connect instantly to your backends.
            </p>
            
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
              <Button size="lg" asChild className="h-12 px-8 text-md font-medium shadow-lg shadow-primary/20 hover:scale-105 transition-transform">
                <Link to={user ? "/dashboard" : "/register"}>
                  Start Building <ArrowRight className="ml-2 w-4 h-4" />
                </Link>
              </Button>
              <Button size="lg" variant="outline" className="h-12 px-8 text-md font-medium hover:bg-muted/50">
                View Documentation
              </Button>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Feature Section */}
      <section className="py-24 bg-card/30 border-t border-border/50 relative px-6">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-3 gap-8">
            <FeatureCard 
               icon={<Zap className="w-6 h-6 text-yellow-500" />}
               title="Lightning Fast Execution"
               desc="Leverage our optimized model wrappers to get evaluation returns in milliseconds. Full ASGI integration built-in."
               delay={0.1}
            />
            <FeatureCard 
               icon={<Activity className="w-6 h-6 text-primary" />}
               title="Real-Time Analytics"
               desc="Watch tests execute live. Our animated dashboard components track every model output graphically."
               delay={0.2}
            />
            <FeatureCard 
               icon={<Shield className="w-6 h-6 text-green-500" />}
               title="Alignment Tracking"
               desc="Securely test against adversarial prompts using built-in Sandboxes and isolated Python execution engines."
               delay={0.3}
            />
          </div>
        </div>
      </section>
      
      {/* Footer */}
      <footer className="border-t border-border py-12 text-center text-muted-foreground bg-card">
        <p>© 2026 SaaSFlow Inc. Powered by Synthetic-Eval.</p>
      </footer>
    </div>
  );
}

function FeatureCard({ icon, title, desc, delay }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ delay, duration: 0.5 }}
      whileHover={{ y: -5 }}
      className="p-8 rounded-2xl glass border border-border/50 transition-colors hover:border-primary/50"
    >
      <div className="w-12 h-12 rounded-xl bg-background border flex items-center justify-center mb-6 shadow-sm">
        {icon}
      </div>
      <h3 className="text-xl font-semibold mb-3">{title}</h3>
      <p className="text-muted-foreground leading-relaxed">{desc}</p>
    </motion.div>
  );
}
