import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const AuthRoute = ({ children }) => {
  const { user } = useAuth();

  if (user) {
    // Redirect authenticated users to the dashboard instead of the login page
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

export default AuthRoute;
